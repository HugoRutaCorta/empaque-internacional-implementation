# Escenarios de validación

## Regla común

Los dos escenarios usan:

- la única base `empaque_internacional`;
- la misma configuración de Odoo Enterprise;
- USD o CRC, seleccionada al crear la base y antes de cargar operaciones;
- las mismas categorías con AVCO y valoración perpetua;
- modelos y flujos estándar de Odoo;
- ningún módulo funcional en `addons/custom`.

Los escenarios nunca coexisten. El setup usa `costing` y `USD` de forma predeterminada. El cargador elimina y reconstruye la base antes de instalar el escenario y la moneda seleccionados.

La moneda no se cambia sobre una base con operaciones. Si la selección solicitada no coincide con una base existente, el setup se detiene hasta que se autorice expresamente su reconstrucción con `--confirm-reset`.

## Escenario `minimal`

Contiene dos productos `VAL-*`, una compra, una fabricación y una venta pequeñas. Su propósito es comprobar rápidamente el flujo completo.

```bash
python3 scripts/load_scenario.py minimal --currency USD --confirm-reset
python3 scripts/validate_environment.py minimal
```

## Escenario `costing`

Contiene cuatro materias primas, tres productos terminados, saldos iniciales, las compras, tres fabricaciones, mano de obra, CIF y las ventas del periodo de agosto de 2026.

```bash
python3 scripts/load_scenario.py costing --currency USD --confirm-reset
python3 scripts/validate_environment.py costing
```

## Efecto destructivo

`--confirm-reset` autoriza para esa ejecución:

1. detener Odoo;
2. eliminar exclusivamente `empaque_internacional`;
3. crear nuevamente `empaque_internacional`;
4. instalar la configuración común con la moneda seleccionada;
5. instalar únicamente el escenario solicitado;
6. comprobar que el escenario alternativo no esté instalado.

El comando no acepta otro nombre de base. Si detecta otra base cuyo nombre empiece con `empaque_`, se detiene sin eliminarla.
