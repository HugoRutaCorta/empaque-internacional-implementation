# Empaque Internacional

Implementación de Odoo Enterprise orientada primero a configuración estándar.

## Inicio local

1. Copiar `.env.example` como `.env` y revisar las rutas locales.
2. Ejecutar `python3 scripts/setup_environment.py`.
3. Abrir `http://127.0.0.1:8071`.

La única base se llama `empaque_internacional`. El usuario y la contraseña local son `admin`. El setup inicial usa `USD` y el escenario `costing` de forma predeterminada.

Si la base ya existe con otra moneda o escenario, el setup se detiene sin modificarla. Reemplazar su contenido siempre requiere `--confirm-reset`.

## Escenarios excluyentes

Cada comando elimina y reconstruye completamente `empaque_internacional`. No conserva cambios manuales.

Para cargar el flujo mínimo:

```bash
python3 scripts/load_scenario.py minimal --currency USD --confirm-reset
python3 scripts/validate_environment.py minimal
```

Para cargar el periodo de costeo:

```bash
python3 scripts/load_scenario.py costing --currency USD --confirm-reset
python3 scripts/validate_environment.py costing
```

Para crear o reconstruir directamente con valores distintos a los predeterminados:

```bash
python3 scripts/setup_environment.py --scenario minimal --currency CRC --confirm-reset
```

Los escenarios, su exclusión mutua y el efecto del reset están documentados en [docs/scenarios.md](docs/scenarios.md). Los resultados del flujo mínimo están en [docs/standard-behavior.md](docs/standard-behavior.md).
Los pasos de comprobación manual están en [docs/manual-validation-use-cases.md](docs/manual-validation-use-cases.md).
Los casos específicos para contrastar la sección de materia prima están en [docs/materia-prima-use-cases.md](docs/materia-prima-use-cases.md).
Los casos específicos para contrastar las órdenes de producción están en [docs/production-order-use-cases.md](docs/production-order-use-cases.md).
Los casos específicos para contrastar los costos de producción están en [docs/production-cost-use-cases.md](docs/production-cost-use-cases.md).
Los casos específicos para contrastar los costos de producto terminado están en [docs/finished-product-cost-use-cases.md](docs/finished-product-cost-use-cases.md).
El caso para contrastar la facturación y el costo final de venta está en [docs/billing-cost-use-case.md](docs/billing-cost-use-case.md).
Los casos para contrastar las salidas, el saldo y la valoración final de producto terminado están en [docs/finished-product-balances-use-cases.md](docs/finished-product-balances-use-cases.md).
La simulación de cuentas industriales está documentada en [docs/costing-account-configuration.md](docs/costing-account-configuration.md).

## Responsabilidades

- `addons/configuration`: configuración estándar reproducible.
- `addons/custom`: personalizaciones expresamente aprobadas; comienza vacío.
- `addons/validation`: datos y escenarios de validación, nunca producción.
- `scripts`: preparación y comprobación externa del ambiente.
