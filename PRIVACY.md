# Privacidad (resumen para el plugin)

La política de privacidad vigente y vinculante de Mateo Finance es la publicada en **<https://mateofinance.com/privacidad>** (términos: <https://mateofinance.com/terminos>). Este documento resume qué datos toca el plugin; si hay diferencias, prevalece la política publicada.

## Qué contiene este repositorio

Solo instrucciones (skills), la configuración de conexión MCP y metadatos de listado. **No contiene ni recopila datos de usuarios, claves ni tokens.** El plugin no ejecuta código propio: toda consulta pasa por el servidor MCP de Mateo Finance, previa autorización OAuth del usuario.

## Datos a los que puede acceder el asistente (tras autorizar)

| Categoría | Detalle | Alcance OAuth |
| --- | --- | --- |
| Productos bancarios | Banco, tipo de producto, moneda, saldo, cupo, fecha de actualización | `finance.read` |
| Movimientos | Fecha, monto, moneda, glosa, comercio, tipo, categoría, estado de clasificación | `finance.read` |
| Pagos próximos | Fecha, producto, monto | `finance.read` |
| Reportes de sincronización | Movimientos nuevos, cambios de saldo, estado por banco, análisis generado por IA | `finance.read` |
| Resumen de cuenta y perfil | Nombre, idioma, zona horaria, fecha de alta; meta financiera (cuando esté habilitada) | `finance.read` / alcance de perfil (pendiente) |
| Categorías | Lectura, creación y asignación a movimientos | `categories.write` |

## Qué NO hace

- No mueve dinero, no paga ni transfiere. El acceso a los bancos es de **solo lectura**.
- No solicita claves bancarias en el chat: los bancos se conectan únicamente desde el sitio de Mateo Finance.
- No entrega asesoría financiera, de inversión ni tributaria.

## Tus controles

- Puedes revocar la conexión desde tu asistente de IA o desde Mateo Finance, y pedir la exportación o eliminación de tus datos escribiendo a <soporte@mateofinance.com>.
- Las skills piden confirmación antes de guardar cambios (clasificaciones, meta).

## Pendiente (ver docs/SUBMISSION.md)

- Aprobar la política de retención de datos y reflejarla en la política publicada.
- Declarar en la política publicada todas las categorías de datos que devuelven las herramientas (incluida la meta financiera), requisito de la revisión de OpenAI.
