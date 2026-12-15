# Resumen de cuenta (get_account_summary), esquema v1

El resumen viene ordenado: **lo urgente arriba, números al medio, análisis de IA al final**. Léelo en este orden. Si un bloque falta o es nulo, omítelo sin inventarlo. Si `schema_version` no es 1, usa los campos que reconozcas y avisa al usuario que el formato cambió.

| # | Bloque | Contenido | Cómo usarlo |
| --- | --- | --- | --- |
| 0 | schema_version, generated_at | Versión y momento de generación | Indica "datos al <fecha>" en el resumen |
| 1 | account | name, language, timezone, member_since | Saludo e idioma; zona horaria para fechas |
| 2 | goal | status (`defined` o `missing`), description, target_amount, currency, target_date, updated_at, next_step | Si `missing`: skill `mateo-financial-goal`. Si `defined`: relacionar el resumen con la meta |
| 3 | attention | pending_classification {count, amount_by_currency, oldest_posted_at, next_step}; auto_classified_to_confirm; upcoming_payments_7d[]; bank_connection_issues[] | **Se atiende primero**: pendientes de clasificar (skill `mateo-classify-movements`), pagos de la semana, bancos con problemas de conexión |
| 4 | balances | as_of, products[], totals_by_currency[{currency, cash, debt, available_credit}] | Sección "Saldos" |
| 5 | spending_last_7d | from, to, totals_by_currency[{currency, expense, real_income, previous_7d_expense, change_pct}], by_category[] (incluye "Sin categoría"), top_merchants[] | Sección "Gastos de los últimos 7 días" y gráfico por categoría |
| 6 | month_to_date | month, totals_by_currency[] | Contexto del mes vs. mes anterior al mismo día |
| 7 | latest_sync | Última sincronización: movimientos nuevos, cambios de saldo, estado por banco | "Qué pasó desde la última vez" |
| 8 | ai_analysis | is_ai_generated, resumen, destacados, alertas; puede ser nulo | Preséntalo como análisis generado por IA |
| 9 | next_steps | Lista ordenada de acciones sugeridas | Propón la primera o las dos primeras al cierre |

## Reglas de lectura

- Solo gasto (`expense`) e ingreso (`real_income`) reales cuentan en `spending_last_7d` y `month_to_date`. Excluye transferencias propias, giros de línea de crédito y pagos de deuda (el servidor ya lo hace).
- Todo total está **por moneda**. Nunca sumes ni compares monedas distintas.
- `change_pct` compara con los 7 días anteriores; si `previous_7d_expense` es 0 o nulo, no calcules porcentajes.
- Los gastos son positivos en `expense` de los totales (no confundir con el signo negativo de `amount` en movimientos).
