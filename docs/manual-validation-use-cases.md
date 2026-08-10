# Casos de uso para validación manual

## Alcance

Estos casos comprueban la configuración estándar y los dos escenarios excluyentes disponibles en la base `empaque_internacional`:

- `minimal`: flujo pequeño de compra, fabricación y venta;
- `costing`: datos y operaciones de agosto de 2026 usados para contrastar el modelo de costeo.

Los casos se dividen así:

- CU-01 a CU-18: escenario `minimal`;
- CU-19 a CU-22: configuración contable e industrial común a ambos escenarios;
- CU-23 en adelante: escenario `costing`.

## Preparación

1. Elegir el grupo de casos que se quiere ejecutar.
2. Para CU-01 a CU-18, cargar `minimal` con `python3 scripts/load_scenario.py minimal --currency USD --confirm-reset`.
3. Para CU-23 en adelante, cargar `costing` con `python3 scripts/load_scenario.py costing --currency USD --confirm-reset`.
4. CU-19 a CU-22 pueden comprobarse con cualquiera de los dos escenarios ya cargado.
5. Abrir <http://127.0.0.1:8071/web?db=empaque_internacional>.
6. Iniciar sesión con el usuario local `admin`.
7. Si se acaba de actualizar la configuración, cerrar la sesión y volver a entrar para renovar los permisos de la interfaz.

> Cada carga elimina y reconstruye `empaque_internacional`. Los dos escenarios no pueden validarse simultáneamente y el reset solo debe ejecutarse después de confirmar la pérdida de los datos actuales.

## CU-01: comprobar las aplicaciones instaladas

**Objetivo:** confirmar que el ambiente Enterprise tiene disponibles los procesos necesarios.

**Pasos:**

1. Abrir el selector de aplicaciones.
2. Abrir Compras.
3. Abrir Inventario.
4. Abrir Manufactura.
5. Abrir Ventas.
6. Abrir Contabilidad.

**Resultado esperado:** todas las aplicaciones abren sin errores.

## CU-02: comprobar la categoría de materia prima

**Objetivo:** validar el método de valoración usado por la materia prima.

**Pasos:**

1. Ir a **Inventario → Configuración → Categorías de producto**.
2. Abrir `Empaque Internacional / Materia prima`.
3. Revisar la sección **Valuación de inventario**.
4. Revisar también **Propiedades de la cuenta**, en la parte inferior del formulario.

**Resultado esperado:**

- Método de costo: `Costo promedio (AVCO)`.
- Valuación de inventario: `Permanente (al facturar)`.
- Cuenta de inventario: `0.113102 Inventario de consumibles`.
- Cuenta de variación: `0.113105 Variación de inventario`.
- Cuenta de gasto: `0.511302 Costo de materia prima`.

## CU-03: comprobar la categoría de producto terminado

**Objetivo:** validar el método de valoración usado por los productos fabricados.

**Pasos:**

1. Ir a **Inventario → Configuración → Categorías de producto**.
2. Abrir `Empaque Internacional / Producto terminado`.
3. Revisar la sección **Valuación de inventario**.
4. Revisar también **Propiedades de la cuenta**, en la parte inferior del formulario.

**Resultado esperado:**

- Método de costo: `Costo promedio (AVCO)`.
- Valuación de inventario: `Permanente (al facturar)`.
- Cuenta de inventario: `0.113101 Inventario de producto para la venta`.
- Cuenta de variación: `0.113105 Variación de inventario`.
- Cuenta de gasto: `0.511301 Costo de producto`.

## CU-04: comprobar el producto de materia prima

**Objetivo:** validar los datos básicos y las existencias de la materia prima.

**Pasos:**

1. Ir a **Inventario → Productos → Productos**.
2. Buscar `VAL-MP-001`.
3. Abrir `Materia prima de validación`.
4. Revisar la referencia interna, categoría, unidad de medida, costo y cantidad a la mano.

**Resultado esperado:**

- Referencia interna: `VAL-MP-001`.
- Categoría: `Empaque Internacional / Materia prima`.
- Unidad de medida: `kg`.
- Costo: `USD 1.000` por kg.
- Cantidad a la mano: `60 kg`.

## CU-05: comprobar la orden de compra

**Objetivo:** validar la adquisición de materia prima.

**Pasos:**

1. Ir a **Compras → Órdenes → Órdenes de compra**.
2. Buscar la referencia de proveedor `VALIDATION-PO-001`.
3. Abrir la orden encontrada.
4. Revisar la línea de `VAL-MP-001`.

**Resultado esperado:**

- Estado: orden de compra confirmada.
- Cantidad: `100 kg`.
- Recibido: `100 kg`.
- Facturado: `100 kg`.
- Precio unitario: `USD 1.000`.
- Total sin impuestos: `USD 100.000`.

## CU-06: comprobar la recepción

**Objetivo:** confirmar que la compra produjo una entrada real de inventario.

**Pasos:**

1. Desde la orden de compra, abrir el botón **Recepción**.
2. Abrir la transferencia relacionada.
3. Revisar la línea de `VAL-MP-001`.
4. Abrir **Detalles** si se necesita revisar el movimiento.

**Resultado esperado:**

- Estado de la recepción: `Hecho`.
- Demanda: `100 kg`.
- Cantidad procesada: `100 kg`.
- Destino: existencias del almacén.
- Documento origen: la orden de compra de validación.

## CU-07: comprobar la factura del proveedor

**Objetivo:** confirmar que la compra quedó facturada.

**Pasos:**

1. Regresar a la orden de compra.
2. Abrir **Facturas de proveedores**.
3. Abrir la factura relacionada.
4. Revisar las líneas, el total y el estado.

**Resultado esperado:**

- La factura está vinculada con la orden de compra.
- Cantidad facturada: `100 kg`.
- Total sin impuestos: `USD 100.000`.
- Estado: `Publicado`.

## CU-08: comprobar la lista de materiales

**Objetivo:** validar la receta del producto terminado.

**Pasos:**

1. Ir a **Manufactura → Productos → Listas de materiales**.
2. Buscar `VAL-PT-001`.
3. Abrir la lista de materiales.
4. Revisar los componentes.
5. Revisar las operaciones.

**Resultado esperado:**

- Producto: `VAL-PT-001`.
- Cantidad de referencia: `1 unidad`.
- Componente: `VAL-MP-001`.
- Consumo por unidad: `2 kg`.
- Existe una operación de transformación asociada al centro de trabajo de validación.

## CU-09: comprobar el centro de trabajo

**Objetivo:** validar el recurso utilizado para costear la operación de fabricación.

**Pasos:**

1. Ir a **Manufactura → Configuración → Centros de trabajo**.
2. Buscar `Centro de trabajo de validación`.
3. Abrir el centro de trabajo.
4. Revisar su costo por hora.
5. Regresar a la lista de materiales y confirmar que la operación utiliza ese centro.

**Resultado esperado:**

- El centro de trabajo existe.
- Costo por hora: `USD 6.000`.
- Cuenta de gasto: `0.511306 Mano de obra directa aplicada`.
- La operación de transformación utiliza este centro.

## CU-10: comprobar la orden de fabricación

**Objetivo:** validar el consumo, la producción y el costo resultante. Los costos no se muestran en el formulario principal de la orden; se consultan en **Vista general**.

**Pasos:**

1. Ir a **Manufactura → Operaciones → Órdenes de fabricación**.
2. Buscar el origen `VALIDATION-MO-001`.
3. Abrir la orden encontrada.
4. Revisar el producto y la cantidad producida.
5. Revisar los componentes consumidos.
6. Abrir la pestaña **Órdenes de trabajo** y revisar la operación terminada.
7. Presionar **Vista general**, en la parte superior derecha de la orden.
8. En **Vista general**, revisar las columnas **Costo unitario** y **Costo real**. No requieren activarse en Ajustes.
9. Revisar las filas inferiores de la tabla:
    - costo unitario;
    - costo total de componentes;
    - costo total de operaciones;
    - costo total de producción.
10. Si una columna está oculta, usar el control de columnas de la propia tabla para mostrarla.

**Resultado esperado:**

- Estado: `Hecho`.
- Producto: `VAL-PT-001`.
- Cantidad producida: `20 unidades`.
- Materia prima consumida: `40 kg`.
- En **Vista general**, costo total de componentes: `USD 40.000`.
- En **Vista general**, costo total de operaciones: `USD 6.000`.
- En **Vista general**, costo total de producción: `USD 46.000`.
- En **Vista general**, costo real o promedio por unidad: `USD 2.300`.

El costo esperado se obtiene así:

```text
40 kg × USD 1.000                 = USD 40.000
60 minutos × USD 6.000 por hora  = USD  6.000
Costo total                      = USD 46.000
USD 46.000 ÷ 20 unidades         = USD  2.300
```

## CU-11: comprobar el producto terminado

**Objetivo:** confirmar que la fabricación generó existencias valoradas.

**Pasos:**

1. Ir a **Inventario → Productos → Productos**.
2. Buscar `VAL-PT-001`.
3. Abrir `Producto terminado de validación`.
4. Revisar la categoría, unidad de medida, costo y cantidad a la mano.
5. Abrir el indicador de cantidad a la mano para consultar los movimientos.

**Resultado esperado:**

- Categoría: `Empaque Internacional / Producto terminado`.
- Unidad de medida: unidades.
- Costo: `USD 2.300` por unidad.
- Cantidad a la mano: `10 unidades`.
- Los movimientos incluyen la entrada de fabricación y la salida al cliente.

## CU-12: comprobar la orden de venta

**Objetivo:** validar la venta del producto terminado.

**Pasos:**

1. Ir a **Ventas → Órdenes → Órdenes de venta**.
2. Buscar la referencia de cliente `VALIDATION-SO-001`.
3. Abrir la orden encontrada.
4. Revisar la línea de `VAL-PT-001`.

**Resultado esperado:**

- Orden confirmada.
- Cantidad: `10 unidades`.
- Precio unitario: `USD 2.500`.
- Total sin impuestos: `USD 25.000`.

## CU-13: comprobar la entrega

**Objetivo:** confirmar que la venta produjo una salida real de inventario.

**Pasos:**

1. Desde la orden de venta, abrir la entrega relacionada.
2. Revisar la línea de `VAL-PT-001`.
3. Revisar la cantidad procesada y el estado.

**Resultado esperado:**

- Estado: `Hecho`.
- Cantidad entregada: `10 unidades`.
- La entrega está vinculada con la orden de venta.

## CU-14: comprobar la factura del cliente

**Objetivo:** confirmar que la venta quedó facturada.

**Pasos:**

1. Regresar a la orden de venta.
2. Abrir la factura relacionada.
3. Revisar las líneas, el total y el estado.

**Resultado esperado:**

- Cantidad facturada: `10 unidades`.
- Total sin impuestos: `USD 25.000`.
- Estado: `Publicado`.
- La factura está vinculada con la orden de venta.

## CU-15: comprobar los saldos finales

**Objetivo:** validar el resultado acumulado de compra, fabricación y venta.

**Pasos:**

1. Abrir `VAL-MP-001` y revisar la cantidad a la mano.
2. Abrir `VAL-PT-001` y revisar la cantidad a la mano.
3. Consultar los movimientos de ambos productos.

**Resultado esperado:**

| Producto | Entrada | Consumo o salida | Saldo |
| --- | ---: | ---: | ---: |
| `VAL-MP-001` | 100 kg | 40 kg | 60 kg |
| `VAL-PT-001` | 20 unidades | 10 unidades | 10 unidades |

## CU-16: comprobar la trazabilidad documental

**Objetivo:** confirmar que es posible seguir el flujo de extremo a extremo.

**Pasos:**

1. Abrir la orden de compra.
2. Desde la compra, abrir la recepción y la factura.
3. Abrir la orden de fabricación y revisar el consumo y la producción.
4. Abrir la orden de venta.
5. Desde la venta, abrir la entrega y la factura.

**Resultado esperado:** puede seguirse esta secuencia mediante documentos y movimientos relacionados:

```text
Compra
  → Recepción
  → Materia prima
  → Fabricación
  → Producto terminado
  → Venta
  → Entrega
  → Factura
```

## CU-17: reconstruir el escenario mínimo

**Objetivo:** confirmar que el cargador reconstruye la misma base sin mezclar ni duplicar operaciones.

**Pasos:**

1. Desde una terminal, entrar al proyecto:

   ```bash
   cd "/Users/hugo/Documents/Ruta Corta/Empaque Iternacional/implementation"
   ```

2. Ejecutar:

   ```bash
   python3 scripts/load_scenario.py minimal --currency USD --confirm-reset --skip-build
   ```

3. Volver a buscar la compra, fabricación y venta de validación.

**Resultado esperado:** `empaque_internacional` se reemplaza, vuelve a contener una sola compra, una sola orden de fabricación y una sola venta de validación, y las existencias no se duplican.

> Este caso elimina todos los datos y cambios manuales existentes en `empaque_internacional`. Solo debe ejecutarse después de confirmar ese impacto.

## CU-18: ejecutar la comprobación automática

**Objetivo:** contrastar la revisión manual con consultas directas y no destructivas.

**Pasos:**

1. Ejecutar desde el proyecto:

   ```bash
   python3 scripts/validate_environment.py minimal --currency USD
   ```

2. Revisar la salida completa.

**Resultado esperado:** todas las verificaciones terminan con `OK` y el script finaliza sin errores.

## CU-19: comprobar la política general de valoración

**Escenario requerido:** `minimal` o `costing`.

**Objetivo:** confirmar que la compañía usa la política seleccionada para el modelo de costeo.

**Pasos:**

1. Ir a **Ajustes → Usuarios y compañías → Compañías** y abrir la compañía activa.
2. Confirmar que la moneda es `USD`.
3. Ir a **Contabilidad → Configuración → Ajustes**.
4. Buscar la sección **Contabilidad de inventario**.
5. Revisar el método de valoración, la periodicidad y el método de costo.

**Resultado esperado:**

- Moneda de la compañía: `USD`.
- Valoración de inventario: `Perpetua (al facturar)`.
- Método de costo: `Costo promedio (AVCO)`.
- Periodicidad de inventario: `Manual`. Esta opción no programa un cierre mensual automático.
- El diario de valoración de inventario tiene un valor asignado por la localización contable.

## CU-20: comprobar las cuentas contables provisionales de costeo

**Escenario requerido:** `minimal` o `costing`.

**Objetivo:** confirmar que el catálogo contiene una sola cuenta para cada función industrial. Los códigos son provisionales hasta que el contador apruebe el plan definitivo.

**Pasos:**

1. Ir a **Contabilidad → Configuración → Plan contable**.
2. Buscar individualmente cada código de la tabla.
3. Abrir cada cuenta y revisar su tipo.

**Resultado esperado:**

| Código | Cuenta | Tipo |
| --- | --- | --- |
| `0.113103` | Producción en proceso | Activo corriente |
| `0.113104` | CIF en proceso | Activo corriente |
| `0.113105` | Variación de inventario | Activo corriente |
| `0.511306` | Mano de obra directa aplicada | Gastos |
| `0.511307` | CIF aplicado | Gastos |
| `0.511308` | Variación de costos de fabricación | Gastos |

La cuenta `0.511308` es para conciliación manual; con AVCO no se espera un asiento automático de variación de fabricación.

## CU-21: comprobar las cuentas WIP

**Escenario requerido:** `minimal` o `costing`.

**Objetivo:** validar la configuración estándar de producción en proceso.

**Pasos:**

1. Ir a **Contabilidad → Configuración → Ajustes**.
2. Abrir **Contabilidad de inventario**.
3. Localizar la sección de **Manufactura**.
4. Revisar las cuentas WIP y WIP overhead.

**Resultado esperado:**

- Cuenta WIP: `0.113103 Producción en proceso`.
- Cuenta WIP overhead: `0.113104 CIF en proceso`.

## CU-22: comprobar la cuenta de la ubicación Producción

**Escenario requerido:** `minimal` o `costing`.

**Objetivo:** confirmar la contrapartida contable de los movimientos de fabricación.

**Pasos:**

1. Ir a **Inventario → Configuración → Ubicaciones**.
2. Buscar y abrir `Production` o `Producción`.
3. Revisar la sección de información contable.

**Resultado esperado:** el campo **Costo de producción** contiene `0.113103 Producción en proceso`.

## CU-23: comprobar los inventarios iniciales

**Escenario requerido:** `costing`.

**Objetivo:** contrastar las cantidades y valores iniciales de materia prima y producto terminado.

**Pasos:**

1. Ir a **Contabilidad → Revisión → Valoración de inventario**.
2. Establecer la fecha de corte al final del `1 de agosto de 2026`, antes de la compra del periodo.
3. Filtrar primero los productos `COST-MP-*` y revisar cantidad, costo unitario y valor.
4. Repetir la revisión con los productos `COST-PT-*`.
5. Para comprobar el origen físico, abrir los movimientos de inventario e identificar `COSTEO-SALDO-INICIAL-MP` y `COSTEO-SALDO-INICIAL-PT`.

> El costo mostrado actualmente en la ficha de un producto AVCO puede haber cambiado por las compras o fabricaciones posteriores. Para validar el costo inicial debe usarse la valoración a la fecha indicada.

**Resultado esperado:**

| Producto | Cantidad inicial | Costo inicial | Valor inicial |
| --- | ---: | ---: | ---: |
| `COST-MP-001` Baja densidad | 34.825 kg | USD 1,14 | USD 39.700,50 |
| `COST-MP-002` Heavy Duty | 41.250 kg | USD 1,11 | USD 45.787,50 |
| `COST-MP-003` Granic | 78.215 kg | USD 0,79 | USD 61.789,85 |
| `COST-MP-004` Aditivo | 23.210 kg | USD 13,53 | USD 314.031,30 |
| **Total** | **177.500 kg** |  | **USD 461.309,15** |

| Producto terminado | Cantidad inicial | Costo inicial aproximado | Valor inicial |
| --- | ---: | ---: | ---: |
| `COST-PT-001` Agrícola 1 | 102.385 kg | USD 2,153670 | USD 220.503,47 |
| `COST-PT-002` Agrícola 2 | 226.452 kg | USD 2,310308 | USD 523.173,91 |
| `COST-PT-003` Agrícola 3 | 82.301 kg | USD 2,590193 | USD 213.175,51 |
| **Total** | **411.138 kg** |  | **USD 956.852,88** |

## CU-24: comprobar la compra del periodo de costeo

**Escenario requerido:** `costing`.

**Objetivo:** validar la compra, recepción y factura del periodo.

**Pasos:**

1. Ir a **Compras → Órdenes → Órdenes de compra**.
2. Buscar la referencia `COSTEO-COMPRA-2026-08`.
3. Abrir la orden, su recepción y su factura.

**Resultado esperado:**

| Producto | Cantidad | Precio unitario | Total |
| --- | ---: | ---: | ---: |
| `COST-MP-002` | 15.000 kg | USD 1,32 | USD 19.800,00 |
| `COST-MP-004` | 2.500 kg | USD 12,45 | USD 31.125,00 |
| **Total** | **17.500 kg** |  | **USD 50.925,00** |

- La recepción está en estado `Hecho`.
- La factura está publicada y vinculada con la compra.

## CU-25: comprobar las listas de materiales

**Escenario requerido:** `costing`.

**Objetivo:** validar la receta usada para distribuir el consumo por kilogramo producido.

**Pasos:**

1. Ir a **Manufactura → Productos → Listas de materiales**.
2. Abrir las listas de `COST-PT-001` y `COST-PT-003`.
3. Revisar componentes, cantidades y operaciones.

**Resultado esperado para 1 kg producido:**

| Componente | Cantidad | Participación |
| --- | ---: | ---: |
| `COST-MP-001` | 0,46 kg | 46 % |
| `COST-MP-002` | 0,28 kg | 28 % |
| `COST-MP-003` | 0,22 kg | 22 % |
| `COST-MP-004` | 0,04 kg | 4 % |

Cada lista contiene las operaciones **Mano de obra directa** y **Costos indirectos de fabricación**.

## CU-26: comprobar los centros de trabajo de costeo

**Escenario requerido:** `costing`.

**Objetivo:** verificar la distribución estándar de mano de obra y CIF.

**Pasos:**

1. Ir a **Manufactura → Configuración → Centros de trabajo**.
2. Abrir `Mano de obra directa`.
3. Revisar costo por hora y cuenta de gasto.
4. Abrir `Costos indirectos de fabricación` y revisar los mismos campos.

**Resultado esperado:**

| Centro | Costo por hora aproximado | Cuenta de gasto |
| --- | ---: | --- |
| Mano de obra directa | USD 13,245681 | `0.511306` |
| Costos indirectos de fabricación | USD 1.958,468583 | `0.511307` |

En el escenario, cada kilogramo producido representa un minuto de duración en cada operación. Por eso la distribución es proporcional a los kilogramos producidos.

## CU-27: comprobar las órdenes de fabricación del periodo

**Escenario requerido:** `costing`.

**Objetivo:** validar cantidades producidas, consumos y costos aplicados.

**Pasos:**

1. Ir a **Manufactura → Operaciones → Órdenes de fabricación**.
2. Buscar los orígenes `COSTEO-OP-01`, `COSTEO-OP-02` y `COSTEO-OP-03`.
3. Abrir cada orden y confirmar que está en estado `Hecho`.
4. Abrir **Vista general** y revisar componentes, operaciones y costo real.

**Resultado esperado:**

| Orden | Producto | Producción |
| --- | --- | ---: |
| `COSTEO-OP-01` | `COST-PT-001` | 1.386,52 kg |
| `COSTEO-OP-02` | `COST-PT-001` | 522,01 kg |
| `COSTEO-OP-03` | `COST-PT-003` | 2.401,83 kg |
| **Total** |  | **4.310,36 kg** |

Totales esperados del periodo, con redondeo contable:

- Consumo de materia prima: `USD 6.731,40`.
- Mano de obra aplicada: `USD 951,56`.
- CIF aplicado: `USD 140.695,73`.
- Valor total de producción: `USD 148.378,69`.

## CU-28: comprobar los asientos de fabricación

**Escenario requerido:** `costing`.

**Objetivo:** validar que la producción utiliza las cuentas industriales configuradas.

**Pasos:**

1. Ir a **Contabilidad → Reportes → Libro mayor**.
2. Establecer el periodo de agosto de 2026.
3. Filtrar sucesivamente por `0.113103`, `0.511306` y `0.511307`.
4. Abrir los apuntes relacionados con las órdenes `COSTEO-OP-*`.

**Resultado esperado:**

- `0.113103 Producción en proceso` recibe los componentes y costos aplicados y se acredita al terminar el producto.
- `0.511306 Mano de obra directa aplicada` registra aproximadamente `USD 951,56` aplicados.
- `0.511307 CIF aplicado` registra aproximadamente `USD 140.695,73` aplicados.
- El saldo final de `0.113103` debe ser cero o presentar únicamente una diferencia de redondeo, porque las tres órdenes están terminadas.
- `0.113104 CIF en proceso` se utiliza en asientos WIP de órdenes abiertas; no se espera saldo por estas órdenes terminadas.
- `0.511308 Variación de costos de fabricación` permanece sin movimientos mientras no se registre una conciliación manual.

## CU-29: comprobar ventas, entrega y factura del periodo

**Escenario requerido:** `costing`.

**Objetivo:** validar el flujo de venta y su costo asociado.

**Pasos:**

1. Ir a **Ventas → Órdenes → Órdenes de venta**.
2. Buscar `COSTEO-VENTA-2026-08`.
3. Abrir la orden, la entrega y la factura.

**Resultado esperado:**

| Producto | Cantidad | Precio unitario | Venta |
| --- | ---: | ---: | ---: |
| `COST-PT-002` | 155.220 kg | USD 3,47 | USD 538.613,40 |
| `COST-PT-003` | 17.603 kg | USD 5,24 | USD 92.239,72 |
| **Total** | **172.823 kg** |  | **USD 630.853,12** |

- La entrega está en estado `Hecho`.
- La factura está publicada.
- El costo de venta esperado del periodo es aproximadamente `USD 420.090,93`.

## CU-30: comprobar los saldos finales del periodo

**Escenario requerido:** `costing`.

**Objetivo:** conciliar las cantidades finales de inventario.

**Pasos:**

1. Ir a **Inventario → Reportes → Existencias**.
2. Filtrar los productos `COST-MP-*` y revisar sus cantidades.
3. Filtrar los productos `COST-PT-*` y revisar sus cantidades.

**Resultado esperado:**

| Producto | Cantidad final |
| --- | ---: |
| `COST-MP-001` | 32.842,2344 kg |
| `COST-MP-002` | 55.043,0992 kg |
| `COST-MP-003` | 77.266,7208 kg |
| `COST-MP-004` | 25.537,5856 kg |
| **Total materia prima** | **190.689,6400 kg** |
| `COST-PT-001` | 104.293,5300 kg |
| `COST-PT-002` | 71.232,0000 kg |
| `COST-PT-003` | 67.099,8300 kg |
| **Total producto terminado** | **242.625,3600 kg** |

## CU-31: conciliar el resumen económico

**Escenario requerido:** `costing`.

**Objetivo:** contrastar los principales totales de Odoo con el modelo de costeo.

**Pasos:**

1. Preparar una hoja para anotar las cifras de la columna **Obtenido** de la tabla inferior.
2. Obtener el inventario inicial:
   - ir a **Contabilidad → Revisión → Valoración de inventario**;
   - establecer la fecha de corte al final del `1 de agosto de 2026`;
   - filtrar los productos cuya referencia comienza con `COST-MP-` y anotar el valor total;
   - cambiar el filtro a `COST-PT-` y anotar el valor total.
3. Obtener las compras:
   - ir a **Compras → Órdenes → Órdenes de compra**;
   - buscar la referencia de proveedor `COSTEO-COMPRA-2026-08`;
   - abrir la orden y anotar el **Total sin impuestos**.
4. Obtener consumo y producción:
   - ir a **Manufactura → Operaciones → Órdenes de fabricación**;
   - abrir `COSTEO-OP-01`, `COSTEO-OP-02` y `COSTEO-OP-03`;
   - entrar en **Vista general** de cada orden;
   - sumar el **Costo total de los componentes** de las tres órdenes y anotarlo como consumo de materia prima;
   - sumar el **Costo real** de los productos fabricados y anotarlo como producción.
5. Obtener las ventas:
   - ir a **Ventas → Órdenes → Órdenes de venta**;
   - buscar la referencia de cliente `COSTEO-VENTA-2026-08`;
   - abrir la orden y anotar el **Total sin impuestos**.
6. Obtener el costo de venta:
   - ir a **Contabilidad → Reportes → Libro mayor**;
   - establecer el periodo del `1 al 31 de agosto de 2026`;
   - filtrar la cuenta `0.511301 Costo de producto`;
   - anotar el movimiento neto del periodo relacionado con la venta.
7. Obtener el inventario final:
   - regresar a **Contabilidad → Revisión → Valoración de inventario**;
   - cambiar la fecha de corte al final del `31 de agosto de 2026`;
   - filtrar `COST-MP-` y anotar el valor total de materia prima;
   - filtrar `COST-PT-` y anotar el valor total de producto terminado;
   - sumar ambos valores y anotar el inventario final total.
8. Calcular el margen con `Ventas - Costo de venta`.
9. Comparar cada cifra obtenida con su importe esperado.

**Resultado esperado:**

| Concepto | Origen en Odoo | Importe esperado | Obtenido |
| --- | --- | ---: | ---: |
| Inventario inicial de materia prima | Valoración al 01/08, `COST-MP-` | USD 461.309,15 |  |
| Inventario inicial de producto terminado | Valoración al 01/08, `COST-PT-` | USD 956.852,88 |  |
| Compras de materia prima | Orden `COSTEO-COMPRA-2026-08` | USD 50.925,00 |  |
| Consumo de materia prima | Componentes de `COSTEO-OP-01/02/03` | USD 6.731,40 |  |
| Producción | Costo real de `COSTEO-OP-01/02/03` | USD 148.378,69 |  |
| Ventas | Orden `COSTEO-VENTA-2026-08` | USD 630.853,12 |  |
| Costo de venta | Libro mayor, cuenta `0.511301` | USD 420.090,93 |  |
| Inventario final de materia prima | Valoración al 31/08, `COST-MP-` | USD 505.502,75 |  |
| Inventario final de producto terminado | Valoración al 31/08, `COST-PT-` | USD 685.140,64 |  |
| Inventario final total | Suma de los dos inventarios finales | USD 1.190.643,39 |  |
| Margen | Ventas menos costo de venta | USD 210.762,19 |  |

Al compararlo con el archivo de referencia se acepta una diferencia absoluta máxima de `USD 0,02` por el momento en que cada sistema redondea. Una diferencia mayor debe investigarse antes de aprobar la configuración.

## CU-32: comprobar los reportes estándar

**Escenario requerido:** `costing`.

**Objetivo:** confirmar dónde se consulta cada resultado sin un reporte personalizado.

**Pasos:**

1. Abrir **Contabilidad → Revisión → Valoración de inventario**.
2. Abrir **Manufactura → Reportes → Análisis de producción**.
3. Abrir los reportes de compras y ventas.
4. Abrir **Contabilidad → Reportes → Libro mayor**.

**Resultado esperado:** los datos pueden consultarse en los reportes estándar. Todavía no existe un único reporte mensual que presente todos los conceptos de CU-31 en una sola pantalla.

## CU-33: reconstruir el escenario de costeo

**Escenario requerido:** `costing`.

**Objetivo:** confirmar que el cargador reconstruye el periodo sin mezclarlo con el escenario mínimo ni duplicar operaciones.

**Pasos:**

1. Desde una terminal, entrar al proyecto.
2. Ejecutar:

   ```bash
   python3 scripts/load_scenario.py costing --currency USD --confirm-reset --skip-build
   ```

3. Volver a buscar los productos `COST-*`, la compra, las tres fabricaciones y la venta del periodo.
4. Confirmar que no existen productos ni documentos con referencias `VAL-*` o `VALIDATION-*`.

**Resultado esperado:** `empaque_internacional` se reemplaza y contiene exclusivamente el escenario `costing`, sin duplicados.

> Este caso elimina todos los datos y cambios manuales existentes en `empaque_internacional`. Solo debe ejecutarse después de confirmar ese impacto.

## CU-34: ejecutar la comprobación automática de costeo

**Escenario requerido:** `costing`.

**Objetivo:** contrastar los casos manuales con consultas no destructivas.

**Pasos:**

1. Ejecutar desde el proyecto:

   ```bash
   python3 scripts/validate_environment.py costing --currency USD
   ```

2. Revisar la salida completa.

**Resultado esperado:** todas las verificaciones terminan con `OK`. La validación automática comprueba configuración, exclusión de escenarios, productos, documentos y cantidades finales; la conciliación contable detallada de CU-28 y CU-31 debe revisarse manualmente.
