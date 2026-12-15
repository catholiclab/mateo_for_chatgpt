# Modelo de datos de Mateo Finance

## Jerarquía

```
Usuario (cuenta Mateo Finance)
 ├─ Meta financiera (opcional, una por usuario)
 ├─ Bancos conectados (solo lectura)
 │   └─ Productos
 │       └─ Movimientos
 ├─ Categorías (12 por defecto + las que cree el usuario)
 └─ Reportes de sincronización (+ análisis de IA)
```

## Productos (get_balances)

| Campo | Significado |
| --- | --- |
| product_id | Identificador del producto |
| bank_name | Banco (por ejemplo Banco de Chile, Banco Consorcio) |
| product_type | `checking` (cuenta corriente), `credit_card`, `credit_line` (línea de crédito), `consumer_loan` (crédito de consumo) |
| currency | Moneda del producto (CLP, USD, ...) |
| credit_limit | Cupo (tarjetas y líneas) |
| balance | Saldo. En tarjetas, líneas y créditos representa deuda |
| updated_at | Última actualización del saldo |

Por moneda se calculan: **efectivo** (cuentas), **deuda** (tarjetas, líneas, créditos) y **crédito disponible**. Nunca se suman monedas distintas.

## Movimientos (get_transactions)

| Campo | Significado |
| --- | --- |
| transaction_id | Identificador (se usa para clasificar) |
| bank_name, product_label | De dónde viene |
| posted_at | Fecha del movimiento |
| amount | Monto con signo, como texto: gastos **negativos**, ingresos positivos |
| currency | Moneda |
| description, merchant | Glosa del banco y comercio normalizado |
| type | Ver tipos |
| category_id, category_name | Categoría asignada (puede estar vacía) |
| classification_status | Ver estados |

Respuesta de la lista: `items`, `total` y `totals_by_currency`. Paginación con `page` y `page_size` (máximo 200).

### Tipos (type)

| type | Cuenta como gasto/ingreso real | Descripción |
| --- | --- | --- |
| expense | Sí (gasto) | Compra o egreso real |
| real_income | Sí (ingreso) | Sueldo, honorarios, ingreso real |
| own_transfer | No | Transferencia entre cuentas propias |
| credit_line_draw | No | Giro de línea de crédito |
| debt_payment | No | Pago de tarjeta, crédito o deuda |

Solo `expense` y `real_income` entran en los resúmenes de gasto e ingreso. Los demás se muestran aparte para no inflar los números.

### Estados de clasificación (classification_status)

| Estado | Significado | Qué hacer |
| --- | --- | --- |
| unclassified | Sin categoría | **Prioridad uno**: clasificar con el usuario |
| auto_classified | La categorizó el sistema | Ofrecer confirmar o corregir |
| confirmed | El usuario la confirmó | Nada |
| corrected | El usuario la corrigió | Nada |

## Categorías (list_categories)

12 por defecto: supermercado, comida, transporte, combustible, hogar, salud, educación, suscripciones, compras, entretenimiento, servicios básicos, comisiones bancarias. El usuario puede crear más (`create_category`). En los resúmenes los movimientos sin categoría aparecen como **"Sin categoría"**.

## Reportes de sincronización (get_change_summary)

Cada sincronización genera un reporte con movimientos nuevos, cambios de saldo y estado por banco, más un **análisis de IA** (`summary`, `highlights`, `warnings`, `month_spending`). El análisis está generado por IA: preséntalo como tal y no como un hecho bancario.

## change_summary

Toda respuesta de herramienta incluye `change_summary`: `new_transactions_since_last_query` (cuántos movimientos nuevos hay desde la última consulta) y `pending_classification` (cuántos siguen sin clasificar). Úsalo para decidir si hay que clasificar antes de analizar.

## Meta financiera

Un objetivo del usuario (descripción, monto, moneda, fecha límite). Aparece en `goal` del resumen de cuenta con `status` `defined` o `missing`.
