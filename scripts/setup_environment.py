#!/usr/bin/env python3
"""Crea una base local e instala únicamente configuración estándar."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DB_NAME = "empaque_validation"
CONFIG = "/etc/odoo/odoo.conf"
ODOO_BIN = "/opt/odoo/odoo-bin"
CONFIGURATION_MODULE = "empaque_configuration"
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


def odoo_command(name: str, command: str) -> None:
    run(
        "docker",
        "compose",
        "run",
        "--rm",
        "--no-deps",
        "--name",
        name,
        "web",
        "sh",
        "-c",
        "chown -R odoo:odoo /var/lib/odoo && exec gosu odoo " + command,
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


def setup(*, build: bool) -> None:
    validate_sources()
    if build:
        run("docker", "compose", "build", "web")

    run("docker", "compose", "up", "-d", "db")
    wait_for_database()
    run("docker", "compose", "stop", "web")

    if not database_exists():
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
    odoo_command(
        "empaque-module-install",
        f"python3 {ODOO_BIN} module install -c {CONFIG} -d {DB_NAME} "
        f"{CONFIGURATION_MODULE}",
    )
    odoo_command(
        "empaque-module-update",
        f"python3 {ODOO_BIN} module upgrade -c {CONFIG} -d {DB_NAME} "
        f"{CONFIGURATION_MODULE}",
    )

    run("docker", "compose", "up", "-d", "web")
    wait_for_odoo()
    print("Configuración instalada en http://127.0.0.1:" + os.environ.get("ODOO_PORT", "8071"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-build", action="store_true")
    args = parser.parse_args()
    setup(build=not args.skip_build)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
