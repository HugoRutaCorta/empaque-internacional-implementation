# Comportamiento estándar comprobado

## Alcance

Esta comprobación usa únicamente modelos y flujos oficiales de Odoo 19 Enterprise. El módulo `empaque_validation` contiene datos ficticios y construye un escenario mínimo; no agrega modelos, campos, vistas, botones, cálculos ni reportes funcionales.

## Escenario ejecutado

- Compra de 100 kg de materia prima a CRC 1.000 por kg.
- Fabricación de 20 unidades terminadas.
- Consumo de 2 kg de materia prima por unidad terminada: 40 kg en total.
- Operación de 3 minutos por unidad en un centro de trabajo de CRC 6.000 por hora: CRC 6.000 de mano de obra/centro de trabajo.
- Venta y entrega de 10 unidades a CRC 2.500 por unidad.

## Resultados observados

| Resultado | Valor |
| --- | ---: |
| Compra y factura de proveedor | CRC 100.000 |
| Materia prima recibida | 100 kg |
| Materia prima consumida | 40 kg |
| Materia prima disponible | 60 kg |
| Costo AVCO de materia prima | CRC 1.000/kg |
| Costo de materiales de la fabricación | CRC 40.000 |
| Costo del centro de trabajo | CRC 6.000 |
| Valor de la producción | CRC 46.000 |
| Costo unitario terminado | CRC 2.300/unidad |
| Producto terminado producido | 20 unidades |
| Producto terminado entregado | 10 unidades |
| Producto terminado disponible | 10 unidades |
| Venta y factura de cliente | CRC 25.000 |
| Costo de venta reconocido | CRC 23.000 |
| Margen bruto del escenario | CRC 2.000 |

La compra, recepción y factura quedaron enlazadas y terminadas. La orden de fabricación quedó terminada. La venta, entrega y factura también quedaron enlazadas y terminadas.

## Hallazgo contable relevante

Odoo calculó correctamente la valoración de la fabricación: CRC 40.000 de materiales más CRC 6.000 del centro de trabajo. En esta versión, esos movimientos internos de fabricación actualizan el valor de inventario, pero no generaron asientos separados de producción en proceso. Los asientos publicados observados corresponden a la compra, la factura de venta y el costo de venta de la entrega.

Por tanto, el flujo estándar cubre el costeo de la orden y la valoración del inventario. Si el cliente exige ver cuentas contables separadas de producción en proceso, mano de obra aplicada o variaciones por cada orden, esa exigencia debe documentarse como una posible brecha antes de aprobar cualquier personalización.

## Cómo repetir la comprobación

```bash
python3 scripts/setup_environment.py --skip-build
python3 scripts/load_validation.py --skip-build
python3 scripts/validate_environment.py
```

El cargador de validación puede ejecutarse nuevamente: las referencias únicas impiden duplicar la compra, la fabricación y la venta.
