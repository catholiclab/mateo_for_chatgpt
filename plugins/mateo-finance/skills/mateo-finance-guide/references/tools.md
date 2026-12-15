# Herramientas del conector Mateo Finance

Todas aceptan el parámetro opcional `objective` (texto breve que describe para qué se consulta; solo métricas, **sin datos personales**). Cuando el resultado alimentará un gráfico, empieza el texto con `panel` (por ejemplo `panel gasto por categoría 7 días`). Toda respuesta incluye `change_summary`.

Antes de depender de una herramienta marcada "puede no existir", verifica que esté en la lista de herramientas disponibles; si no está, usa la alternativa.

## Lectura

| Herramienta | Para qué | Parámetros |
| --- | --- | --- |
| get_account_summary (puede no existir) | Resumen ordenado de la cuenta, esquema v1: cuenta, meta, atención, saldos, gastos de 7 días, mes en curso, última sincronización, análisis de IA, próximos pasos | — |
| get_change_summary | Último reporte de sincronización con análisis de IA | — |
| get_balances | Saldos por producto | — |
| get_transactions | Movimientos | period_from, period_to, category_id, type, bank, page, page_size (≤200); filtro por estado de clasificación si el servidor lo ofrece |
| get_pending_classification (puede no existir) | Lista paginada de movimientos sin clasificar | page, page_size |
| get_spending_summary (puede no existir) | Total por categoría para un rango | period_from, period_to |
| get_upcoming_payments | Pagos próximos | days |
| list_categories | Categorías disponibles | — |
| get_usage_guide | Guía de uso que publica el servidor | — |
| get_account_profile (puede no existir) | Datos de perfil de la cuenta | — |

## Escritura (piden confirmación del usuario antes de usarlas)

| Herramienta | Efecto | Parámetros |
| --- | --- | --- |
| create_category | Crea una categoría | name |
| update_category | Cambia la categoría de un movimiento; con `apply_to_merchant` la aplica a ese comercio | transaction_id, category_id, apply_to_merchant |
| classify_pending | Clasifica hasta 100 movimientos de una vez | items[]: transaction_id, category_id, type (opcional) |
| set_financial_goal (puede no existir) | Guarda, actualiza o borra la meta del usuario | description, target_amount?, currency?, target_date? |
| trigger_sync | Pide sincronizar un banco (máx. 2 por día) | bank |
| get_onboarding_link | Enlace para conectar bancos en app.mateofinance.com | — |

## Reglas de uso

- Parte siempre por `get_account_summary`; si no existe, por `get_change_summary` + `get_balances`.
- Las herramientas de escritura cambian los datos del usuario: confirma primero lo que vas a guardar (ver skill `mateo-classify-movements`).
- No uses `trigger_sync` sin que el usuario lo pida o lo acepte; el límite es 2 por día.
- Nunca pidas ni aceptes claves bancarias; para conectar bancos usa `get_onboarding_link`.
