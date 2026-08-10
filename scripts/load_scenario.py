#!/usr/bin/env python3
"""Reconstruye la única base y carga uno de los escenarios excluyentes."""

from __future__ import annotations

import argparse

from setup_environment import (
    CURRENCIES,
    DEFAULT_CURRENCY,
    SCENARIOS,
    setup,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reemplaza empaque_internacional y carga un escenario."
    )
    parser.add_argument("scenario", choices=tuple(SCENARIOS))
    parser.add_argument("--currency", choices=CURRENCIES, default=DEFAULT_CURRENCY)
    parser.add_argument("--confirm-reset", action="store_true")
    parser.add_argument("--skip-build", action="store_true")
    args = parser.parse_args()

    if not args.confirm_reset:
        raise SystemExit(
            "STOP: esta operación elimina todo el contenido de empaque_internacional. "
            "Revise el impacto y repita con --confirm-reset."
        )

    setup(
        build=not args.skip_build,
        currency=args.currency,
        scenario=args.scenario,
        reset=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
