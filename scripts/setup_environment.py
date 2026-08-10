#!/usr/bin/env python3
"""Prepara la única base con configuración y un escenario seleccionado."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DB_NAME = "empaque_internacional"
CONFIG = "/etc/odoo/odoo.conf"
ODOO_BIN = "/opt/odoo/odoo-bin"
CONFIGURATION_MODULE = "empaque_configuration"
DEFAULT_CURRENCY = "USD"
DEFAULT_SCENARIO = "costing"
CURRENCIES = ("USD", "CRC")
SCENARIOS = {
    "minimal": "empaque_validation",
    "costing": "empaque_costing",
}
STANDARD_MODULES = (
    "web_enterprise",
    "account_accountant",
    "l10n_cr",
    "purchase",
    "stock",
    "mrp",
    "mrp_account",
    "sale_management",
    "hr",
    "hr_attendance",
)


def run(*args: str, capture: bool = False) -> str:
    result = subprocess.run(
        args,
        cwd=ROOT,
        check=True,
        text=True,
        capture_output=capture,
    )
    return result.stdout.strip() if capture else ""


def validate_sources() -> None:
    rendered = json.loads(
        run("docker", "compose", "config", "--format", "json", capture=True)
    )
    build_contexts = rendered["services"]["web"]["build"].get(
        "additional_contexts", {}
    )
    source = Path(build_contexts.get("odoo_source", ""))
    if not (source / "odoo-bin").is_file():
        raise SystemExit(f"STOP: código base de Odoo no encontrado en {source}")

    enterprise_mount = next(
        (
            volume
            for volume in rendered["services"]["web"].get("volumes", [])
            if volume.get("target") == "/opt/enterprise-addons"
        ),
        None,
    )
    enterprise = Path(enterprise_mount["source"]) if enterprise_mount else None
    if not enterprise or not (enterprise / "web_enterprise" / "__manifest__.py").is_file():
        raise SystemExit(f"STOP: Odoo Enterprise 19.0 no encontrado en {enterprise}")


def wait_for_database() -> None:
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        result = subprocess.run(
            ("docker", "compose", "exec", "-T", "db", "pg_isready", "-U", "odoo"),
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        if result.returncode == 0:
            return
        time.sleep(2)
    raise SystemExit("STOP: PostgreSQL no alcanzó el estado saludable")


def database_exists() -> bool:
    value = run(
        "docker",
        "compose",
        "exec",
        "-T",
        "db",
        "psql",
        "-U",
        "odoo",
        "-d",
        "postgres",
        "-Atc",
        f"SELECT 1 FROM pg_database WHERE datname = '{DB_NAME}';",
        capture=True,
    )
    return value == "1"


def odoo_command(
    name: str,
    command: str,
    *,
    environment: dict[str, str] | None = None,
) -> None:
    arguments = [
        "docker",
        "compose",
        "run",
        "--rm",
        "--no-deps",
        "--name",
        name,
    ]
    for key, value in sorted((environment or {}).items()):
        arguments.extend(("-e", f"{key}={value}"))
    arguments.extend(
        (
            "web",
            "sh",
            "-c",
            "chown -R odoo:odoo /var/lib/odoo && exec gosu odoo " + command,
        )
    )
    run(*arguments)


def empaque_databases() -> list[str]:
    output = run(
        "docker",
        "compose",
        "exec",
        "-T",
        "db",
        "psql",
        "-U",
        "odoo",
        "-d",
        "postgres",
        "-Atc",
        "SELECT datname FROM pg_database "
        "WHERE datname LIKE 'empaque_%' ORDER BY datname;",
        capture=True,
    )
    return [line for line in output.splitlines() if line]


def reset_database() -> None:
    databases = empaque_databases()
    unexpected = [database for database in databases if database != DB_NAME]
    if unexpected:
        raise SystemExit(
            "STOP: se detectaron bases empaque_ no autorizadas: "
            + ", ".join(unexpected)
        )
    print("Bases detectadas:", ", ".join(databases) if databases else "ninguna")
    print(f"Base que será reemplazada: {DB_NAME}")
    if database_exists():
        run(
            "docker",
            "compose",
            "exec",
            "-T",
            "db",
            "dropdb",
            "-U",
            "odoo",
            DB_NAME,
        )


def database_selection() -> tuple[str, list[str]]:
    currency = run(
        "docker",
        "compose",
        "exec",
        "-T",
        "db",
        "psql",
        "-U",
        "odoo",
        "-d",
        DB_NAME,
        "-Atc",
        "SELECT rc.name FROM res_company company "
        "JOIN res_currency rc ON rc.id = company.currency_id "
        "ORDER BY company.id LIMIT 1;",
        capture=True,
    )
    modules = run(
        "docker",
        "compose",
        "exec",
        "-T",
        "db",
        "psql",
        "-U",
        "odoo",
        "-d",
        DB_NAME,
        "-Atc",
        "SELECT name FROM ir_module_module "
        "WHERE name IN ('empaque_validation', 'empaque_costing') "
        "AND state = 'installed' ORDER BY name;",
        capture=True,
    )
    return currency, [line for line in modules.splitlines() if line]


def validate_existing_selection(currency: str, scenario: str) -> None:
    current_currency, installed_scenarios = database_selection()
    expected_module = SCENARIOS[scenario]
    if current_currency != currency or installed_scenarios != [expected_module]:
        installed = ", ".join(installed_scenarios) if installed_scenarios else "ninguno"
        raise SystemExit(
            "STOP: la base existente no coincide con la selección solicitada.\n"
            f"Actual: moneda={current_currency}, escenario={installed}.\n"
            f"Solicitado: moneda={currency}, escenario={expected_module}.\n"
            "No se modificó la base. Para reemplazarla, revise el impacto y "
            "repita con --confirm-reset."
        )


def verify_selection(currency: str, scenario: str) -> None:
    current_currency, installed_scenarios = database_selection()
    expected_module = SCENARIOS[scenario]
    if current_currency != currency or installed_scenarios != [expected_module]:
        raise SystemExit(
            "STOP: no se pudo verificar la selección instalada: "
            f"moneda={current_currency}, escenarios={installed_scenarios}"
        )


def wait_for_odoo() -> None:
    port = os.environ.get("ODOO_PORT", "8071")
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(
                f"http://127.0.0.1:{port}/web/login", timeout=2
            ) as response:
                if response.status == 200:
                    return
        except Exception:
            time.sleep(2)
    raise SystemExit(f"STOP: Odoo no respondió en el puerto {port}")


def setup(*, build: bool, currency: str, scenario: str, reset: bool) -> None:
    validate_sources()
    run("docker", "compose", "up", "-d", "db")
    wait_for_database()
    exists = database_exists()
    if exists and not reset:
        validate_existing_selection(currency, scenario)

    if build:
        run("docker", "compose", "build", "web")

    run("docker", "compose", "stop", "web")
    if reset:
        reset_database()
        exists = False

    if not exists:
        odoo_command(
            "empaque-db-init",
            f"python3 {ODOO_BIN} db -c {CONFIG} init {DB_NAME} "
            "--country CR --language es_419 --username admin --password admin",
        )

    odoo_command(
        "empaque-standard-modules",
        f"python3 {ODOO_BIN} module install -c {CONFIG} -d {DB_NAME} "
        + " ".join(STANDARD_MODULES),
    )
    currency_environment = {"EMPAQUE_CURRENCY": currency}
    odoo_command(
        "empaque-module-install",
        f"python3 {ODOO_BIN} module install -c {CONFIG} -d {DB_NAME} "
        f"{CONFIGURATION_MODULE}",
        environment=currency_environment,
    )
    odoo_command(
        "empaque-module-update",
        f"python3 {ODOO_BIN} module upgrade -c {CONFIG} -d {DB_NAME} "
        f"{CONFIGURATION_MODULE}",
        environment=currency_environment,
    )

    scenario_module = SCENARIOS[scenario]
    odoo_command(
        f"empaque-{scenario}-install",
        f"python3 {ODOO_BIN} module install -c {CONFIG} -d {DB_NAME} "
        f"{scenario_module}",
    )
    verify_selection(currency, scenario)

    run("docker", "compose", "up", "-d", "web")
    wait_for_odoo()
    port = os.environ.get("ODOO_PORT", "8071")
    print(
        f"Base preparada con moneda={currency} y escenario={scenario}: "
        f"http://127.0.0.1:{port}/web?db={DB_NAME}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Prepara empaque_internacional; por defecto usa USD y costing."
    )
    parser.add_argument("--currency", choices=CURRENCIES, default=DEFAULT_CURRENCY)
    parser.add_argument("--scenario", choices=tuple(SCENARIOS), default=DEFAULT_SCENARIO)
    parser.add_argument("--confirm-reset", action="store_true")
    parser.add_argument("--skip-build", action="store_true")
    args = parser.parse_args()
    setup(
        build=not args.skip_build,
        currency=args.currency,
        scenario=args.scenario,
        reset=args.confirm_reset,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
