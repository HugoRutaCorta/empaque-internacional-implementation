# Empaque Internacional

Implementación de Odoo Enterprise orientada primero a configuración estándar.

## Inicio local

1. Copiar `.env.example` como `.env` y revisar las rutas locales.
2. Ejecutar `python3 scripts/setup_environment.py`.
3. Abrir `http://127.0.0.1:8071`.

La base inicial se llama `empaque_validation`. El usuario y la contraseña local son `admin`.

## Validación mínima

Para cargar un flujo pequeño de compra, fabricación y venta usando solamente funciones estándar:

```bash
python3 scripts/load_validation.py --skip-build
python3 scripts/validate_environment.py
```

Los resultados y su interpretación están en [docs/standard-behavior.md](docs/standard-behavior.md).
Los pasos de comprobación manual están en [docs/manual-validation-use-cases.md](docs/manual-validation-use-cases.md).

## Responsabilidades

- `addons/configuration`: configuración estándar reproducible.
- `addons/custom`: personalizaciones expresamente aprobadas; comienza vacío.
- `addons/validation`: datos y escenarios de validación, nunca producción.
- `scripts`: preparación y comprobación externa del ambiente.
