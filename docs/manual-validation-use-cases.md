# Casos de uso para validación manual

## Alcance

Estos casos comprueban la configuración estándar y el escenario mínimo instalado en la base `empaque_internacional`. No validan todavía los datos completos del modelo de costeo original.

## Preparación

1. Cargar el escenario con `python3 scripts/load_scenario.py minimal --confirm-reset`.
2. Abrir <http://127.0.0.1:8071/web?db=empaque_internacional>.
3. Iniciar sesión con el usuario local `admin`.
4. Si se acaba de actualizar la configuración, cerrar la sesión y volver a entrar para renovar los permisos de la interfaz.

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

**Resultado esperado:**

- Método de costo: `Costo promedio (AVCO)`.
- Valuación de inventario: `Permanente (al facturar)`.

## CU-03: comprobar la categoría de producto terminado

**Objetivo:** validar el método de valoración usado por los productos fabricados.

**Pasos:**

1. Ir a **Inventario → Configuración → Categorías de producto**.
2. Abrir `Empaque Internacional / Producto terminado`.
3. Revisar la sección **Valuación de inventario**.

**Resultado esperado:**

- Método de costo: `Costo promedio (AVCO)`.
- Valuación de inventario: `Permanente (al facturar)`.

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
8. En **Vista general**, abrir el menú **Mostrar** identificado con el icono de filtro.
9. Activar las opciones disponibles para:
   - costos unitarios;
   - costos de la orden de fabricación;
   - costos de la lista de materiales;
   - costos reales.
10. Revisar las filas inferiores de la tabla:
    - costo unitario;
    - costo total de componentes;
    - costo total de operaciones;
    - costo total de producción.
11. Revisar también la sección **Desglose de costos de productos** y su costo total promedio por unidad.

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
   python3 scripts/load_scenario.py minimal --confirm-reset --skip-build
   ```

3. Volver a buscar la compra, fabricación y venta de validación.

**Resultado esperado:** `empaque_internacional` se reemplaza, vuelve a contener una sola compra, una sola orden de fabricación y una sola venta de validación, y las existencias no se duplican.

> Este caso elimina todos los datos y cambios manuales existentes en `empaque_internacional`. Solo debe ejecutarse después de confirmar ese impacto.

## CU-18: ejecutar la comprobación automática

**Objetivo:** contrastar la revisión manual con consultas directas y no destructivas.

**Pasos:**

1. Ejecutar desde el proyecto:

   ```bash
   python3 scripts/validate_environment.py minimal
   ```

2. Revisar la salida completa.

**Resultado esperado:** todas las verificaciones terminan con `OK` y el script finaliza sin errores.
