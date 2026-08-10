# Configuración contable simulada de costeo

## Alcance

Esta configuración permite validar el modelo de costeo usando funciones estándar de Odoo 19 Enterprise. Las cuentas son provisionales y deben ser revisadas por el responsable contable antes de utilizarse fuera de una prueba.

No se agregan modelos, campos, botones ni cálculos funcionales personalizados.

## Cuentas existentes utilizadas

| Código | Cuenta | Uso |
| --- | --- | --- |
| `0.113101` | Inventario de producto para la venta | Valoración de producto terminado |
| `0.113102` | Inventario de consumibles | Valoración de materia prima |
| `0.511301` | Costo de producto | Costo de venta de producto terminado |
| `0.511302` | Costo de materia prima | Contrapartida de materia prima |

## Cuentas simuladas

| Código | Cuenta | Uso estándar configurado |
| --- | --- | --- |
| `0.113103` | Producción en proceso | WIP y costo de producción de la ubicación Producción |
| `0.113104` | CIF en proceso | Contrapartida temporal del overhead en los asientos WIP |
| `0.113105` | Variación de inventario | Contrapartida del cierre de valoración |
| `0.511306` | Mano de obra directa aplicada | Cuenta de gasto del centro de trabajo de mano de obra |
| `0.511307` | CIF aplicado | Cuenta de gasto del centro de trabajo de CIF |
| `0.511308` | Variación de costos de fabricación | Conciliación manual de diferencias de fabricación |

La cuenta `0.511308` se crea para documentar y conciliar diferencias. Odoo no la utiliza automáticamente para separar variaciones de fabricación mientras se mantenga AVCO.

## Política configurada

- Método de costo: AVCO.
- Valoración de inventario: perpetua al facturar.
- Periodicidad del cierre: manual; el procedimiento se ejecuta mensualmente después de revisar los importes.
- WIP: `0.113103`.
- WIP overhead: `0.113104`.
- Costo de producción de la ubicación Producción: `0.113103`.
- Variación de las cuentas de valoración de materia prima y producto terminado: `0.113105`.
- Distribución de mano de obra y CIF: proporcional a la duración de las operaciones; en el escenario de costeo la duración se expresa proporcionalmente a los kilogramos producidos.

## Limitación contable

Esta configuración reproduce un flujo coherente para la validación. No constituye aprobación del catálogo contable, de la política de capitalización ni del tratamiento fiscal. Esas decisiones corresponden al responsable contable de la empresa.
