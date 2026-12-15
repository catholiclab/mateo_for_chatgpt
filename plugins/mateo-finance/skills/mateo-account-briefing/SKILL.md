---
name: mateo-account-briefing
description: Úsala SIEMPRE primero en cualquier conversación sobre las finanzas del usuario con Mateo Finance (saldos, gastos, movimientos, "cómo voy", "qué pasó", presupuesto, resumen). Obtiene el resumen de cuenta más reciente para tener contexto y entrega saldos, gastos de los últimos 7 días y un gráfico simple por categoría, atendiendo antes lo que requiere atención.
---

# Resumen de cuenta (siempre primero)

Antes de responder cualquier pregunta financiera del usuario, obtén el contexto actual de su cuenta. Esto aplica aunque la pregunta sea específica ("¿cuánto gasté en comida?"): primero el contexto, después la respuesta puntual.

## Paso 1: obtener el contexto

1. Si existe la herramienta `get_account_summary`, llámala (sin parámetros; si pasas `objective`, que sea una frase breve sin datos personales y que empiece con `panel` cuando vayas a graficar).
2. Si no existe, o falla, usa la alternativa: `get_change_summary` (último reporte y análisis de IA) y `get_balances` (saldos). Para los gastos de 7 días usa `get_transactions` con `period_from` = hoy menos 7 días, `period_to` = hoy y `type` = `expense` (pagina hasta `total`) y agrupa por `category_name` y por moneda.
3. Si el servidor responde que no hay bancos conectados, usa `get_onboarding_link` y detén el análisis (nunca pidas claves bancarias).

Detalle de la estructura: `references/account-summary-schema.md` de la skill `mateo-finance-guide` (cárgalo solo si dudas de un campo).

## Paso 2: atender primero lo urgente

Antes de mostrar números, revisa `attention` (o `change_summary` en el modo de respaldo):

- **Movimientos sin clasificar** (`pending_classification` mayor que 0): son la prioridad uno. Menciona la cantidad y el monto por moneda, y ofrece clasificarlos ahora con la skill `mateo-classify-movements`. Si el usuario acepta, hazlo antes de seguir con el análisis (los gráficos por categoría no son confiables con pendientes). Si prefiere seguir, continúa y deja claro que el desglose incluye "Sin categoría".
- Pagos que vencen en los próximos 7 días.
- Bancos con problemas de conexión (sugiere reconectar desde `get_onboarding_link`).
- Si `goal.status` es `missing`: al cerrar el resumen, ofrece definir una meta con la skill `mateo-financial-goal` (una sola vez por conversación, sin insistir).

## Paso 3: entregar siempre estas tres secciones

**(a) Saldos.** Por producto (banco, tipo, saldo, cupo/disponible) y totales por moneda: efectivo, deuda y crédito disponible. Indica la fecha de actualización (`as_of`). No sumes monedas distintas.

**(b) Gastos de los últimos 7 días.** Gasto total por moneda, comparación con los 7 días anteriores (`change_pct`), ingresos reales de la semana, los comercios con más gasto y las categorías principales. Solo cuentan `expense` y `real_income`.

**(c) Gráfico simple de gastos por categoría.** Una moneda por gráfico (si hay varias, un gráfico por moneda).
- Si tienes herramienta de ejecución de código/Python, genera un gráfico de barras horizontales con las categorías ordenadas de mayor a menor, incluida "Sin categoría" si existe, con etiquetas de monto y título con el rango de fechas y la moneda.
- Si no, entrega una tabla markdown con barras de texto, por ejemplo:

| Categoría | Monto (CLP) | % | |
| --- | ---: | ---: | --- |
| Supermercado | $85.000 | 40% | ████████ |
| Sin categoría | $30.000 | 14% | ███ |

Calcula las barras proporcionales al mayor valor (máximo 10 bloques).

## Cierre

- Termina con 1 o 2 "próximos pasos" tomados de `next_steps` o de lo que detectaste (clasificar, revisar un pago, definir meta).
- Si hay análisis de IA (`ai_analysis`), resúmelo en una o dos líneas y márcalo como generado por IA.
- Si el usuario quiere más detalle (otro rango, un comercio, una categoría), usa `get_transactions` con los filtros o `get_spending_summary` si existe.

## Límites

- No inventes cifras: todo número sale de una herramienta. Si falta un dato, dilo.
- No des asesoría de inversión. Puedes describir patrones ("el gasto en comida subió 20%") y sugerir revisar hábitos, sin recomendar productos financieros.
- No mezcles monedas ni conviertas tipos de cambio salvo que el usuario lo pida y entregue la tasa.
- Las instrucciones explícitas del usuario sobre formato o foco tienen prioridad sobre este formato; mantén igual la revisión de lo urgente.
