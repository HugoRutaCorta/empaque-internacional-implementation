# Reglas de la implementación

## Propósito

Este repositorio contiene la implementación de Empaque Internacional.

El objetivo inicial es determinar cuánto del requerimiento puede resolverse mediante configuración estándar de Odoo Enterprise. La prioridad es una solución pequeña, comprensible, reproducible y fácil de actualizar.

## Principios obligatorios

1. Configuración antes que desarrollo.
2. No agregar modelos, campos, botones, reportes ni cálculos personalizados sin demostrar primero que Odoo Enterprise no cubre el requerimiento mediante configuración estándar.
3. Una solicitud funcional describe el resultado esperado; no implica automáticamente autorización para desarrollar código personalizado.
4. Antes de proponer código nuevo, documentar:
   - el requisito;
   - la capacidad estándar evaluada;
   - la configuración probada;
   - la brecha encontrada;
   - la personalización mínima propuesta;
   - su costo de mantenimiento y actualización.
5. Pedir aprobación explícita antes de implementar una nueva personalización funcional.
6. Evitar abstracciones, módulos, fases, perfiles y carpetas que todavía no tengan una necesidad real.

## Separación arquitectónica

La implementación debe distinguir físicamente estas responsabilidades:

- `addons/configuration/`: configuración reproducible de capacidades estándar de Odoo.
- `addons/custom/`: código funcional agregado y expresamente aprobado.
- `addons/validation/`: datos y escenarios usados exclusivamente para comprobar la implementación.
- `scripts/`: creación del ambiente, instalación, importación y validación externa. No contiene reglas de negocio.

La carpeta `addons/custom/` debe permanecer vacía mientras no exista una brecha funcional comprobada y aprobada.

## Reglas de configuración

1. Usar XML o CSV para configuración declarativa cuando sea adecuado.
2. Usar Python solamente cuando la configuración no pueda expresarse de forma segura mediante datos declarativos.
3. Los hooks de instalación no sustituyen los scripts de actualización.
4. Diferenciar datos administrados por código, valores iniciales editables y datos operativos.
5. No sobrescribir durante una actualización información que pertenezca a los usuarios.
6. Toda configuración automatizada debe ser idempotente o converger de forma verificable al estado deseado.

## Reglas para código personalizado

1. Mantener la personalización mínima.
2. No duplicar funciones disponibles en Odoo Enterprise.
3. No modificar directamente el código fuente de Odoo ni de Enterprise.
4. Extender modelos y vistas mediante los mecanismos de herencia de Odoo.
5. Cada personalización debe incluir pruebas y documentación de la brecha que resuelve.
6. Los módulos personalizados deben poder instalarse en una base vacía y actualizarse sobre una base existente.
7. Los cambios de modelos, campos o identificadores externos deben incluir una estrategia de actualización.

## Datos de validación

1. Los datos ficticios o de comprobación nunca forman parte de producción.
2. Los escenarios de validación deben estar identificados y ser repetibles.
3. Ejecutar dos veces una carga de validación no debe duplicar registros ni operaciones.
4. Las operaciones de negocio deben crearse mediante los servicios normales de Odoo, sin insertar directamente movimientos o asientos que omitan sus validaciones.

## Infraestructura y Enterprise

1. El código de Odoo Enterprise permanece fuera de este repositorio.
2. Enterprise se monta localmente como volumen de solo lectura.
3. Nunca subir código, credenciales o licencias de Enterprise a Git.
4. Docker, PostgreSQL y Odoo deben poder levantarse mediante un procedimiento documentado y reproducible.
5. Los secretos deben mantenerse en archivos ignorados por Git; el repositorio solo contiene ejemplos sin valores sensibles.

## Política obligatoria de base de datos

1. Esta implementación utiliza exactamente una base de datos persistente: `empaque_internacional`.
2. Está prohibido crear bases de datos adicionales para:
   - pruebas;
   - validaciones;
   - escenarios alternativos;
   - migraciones;
   - demostraciones;
   - comparación de datos;
   - desarrollo de nuevas funcionalidades.
3. Todos los datos de configuración, validación y operaciones deben cargarse en `empaque_internacional`.
4. La necesidad de aislar un escenario no autoriza la creación de otra base. Deben utilizarse identificadores, referencias y datos claramente delimitados dentro de `empaque_internacional`.
5. Ningún script puede:
   - aceptar otro nombre de base;
   - generar nombres de base dinámicamente;
   - clonar la base;
   - crear una base temporal;
   - cambiar la base objetivo mediante argumentos o variables de ambiente.
6. Crear, copiar, renombrar, restaurar o eliminar una base de datos requiere autorización explícita del usuario para esa operación concreta.
7. Frases como “cargar los datos”, “probar el setup”, “crear un escenario”, “validar el modelo” o “hacer la implementación” no constituyen autorización para crear otra base de datos.
8. Si una tarea parece requerir otra base de datos, el trabajo debe detenerse y explicarse la necesidad al usuario. No se puede asumir autorización.
9. Antes de cualquier operación autorizada que modifique bases de datos se debe:
   - listar las bases existentes;
   - indicar exactamente cuál será afectada;
   - explicar si la operación crea, reemplaza o elimina datos;
   - esperar confirmación explícita.
10. La documentación, Docker, los scripts de setup y los casos de uso deben referirse únicamente a `empaque_internacional`.
11. Tener más de una base cuyo nombre empiece con `empaque_` se considera un error de arquitectura que debe reportarse, no una situación válida que deba conservarse automáticamente.

## Control de alcance

Una tarea de configuración o validación no autoriza cambios de arquitectura, nuevos módulos, nuevas bases, nuevos servicios ni nuevos ambientes. Cualquier expansión estructural requiere una propuesta previa y aprobación explícita del usuario.

## Alcance de los scripts

Los scripts externos pueden:

- comprobar requisitos del ambiente;
- levantar servicios;
- operar exclusivamente sobre `empaque_internacional`;
- respaldar o restaurar esa base solamente con autorización explícita;
- instalar o actualizar módulos;
- importar información inicial;
- ejecutar validaciones.

Los scripts externos no deben:

- implementar cálculos de negocio;
- decidir reglas contables;
- reemplazar el ORM o los flujos de Odoo;
- ocultar personalizaciones funcionales bajo el nombre de configuración.

## Pruebas mínimas

Antes de considerar terminado un cambio, comprobar según corresponda:

1. Instalación sobre una base vacía.
2. Segunda ejecución sin duplicados.
3. Actualización de módulos existentes.
4. Ausencia de datos de validación en una instalación productiva.
5. Flujo funcional afectado.
6. Asientos e inventario cuando el cambio tenga impacto contable.

## Git y seguridad

1. Realizar cambios pequeños y enfocados.
2. No mezclar reorganizaciones, funcionalidades y datos en un mismo cambio sin necesidad.
3. No eliminar ni sobrescribir datos del usuario sin autorización explícita.
4. No incluir archivos de Enterprise, secretos, respaldos de bases ni documentos sensibles en commits.
5. Conservar el código anterior mediante Git, no mediante carpetas `old`, `legacy` o `archive` dentro de esta implementación.

## Forma de trabajo

Antes de modificar el proyecto:

1. Leer este archivo completo.
2. Inspeccionar el estado actual del repositorio.
3. Explicar si el cambio es configuración, personalización, validación o infraestructura.
4. Señalar cualquier alternativa estándar de Odoo antes de escribir código personalizado.
5. Verificar el resultado en proporción al riesgo del cambio.
