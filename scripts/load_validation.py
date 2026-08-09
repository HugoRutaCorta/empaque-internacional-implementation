#!/usr/bin/env python3
"""Instala el escenario mínimo de validación en la base local."""

from __future__ import annotations

import argparse

from setup_environment import (
    CONFIG,
    DB_NAME,
    ODOO_BIN,
    odoo_command,
    run,
    validate_sources,
    wait_for_odoo,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-build", action="store_true")
    args = parser.parse_args()

    validate_sources()
    if not args.skip_build:
        run("docker", "compose", "build", "web")
    run("docker", "compose", "stop", "web")
    odoo_command(
        "empaque-validation-install",
        f"python3 {ODOO_BIN} module install -c {CONFIG} -d {DB_NAME} "
        "empaque_validation",
    )
    run("docker", "compose", "up", "-d", "web")
    wait_for_odoo()
    print("Escenario mínimo de validación instalado")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

