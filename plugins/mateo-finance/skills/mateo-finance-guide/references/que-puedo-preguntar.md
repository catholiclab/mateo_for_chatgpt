# Qué puedo preguntar a Mateo Finance

Mateo Finance conecta tus bancos en Chile (**solo lectura**) con tu asistente de IA. Puedes preguntar en lenguaje natural; el asistente consulta tus datos reales con el conector MCP **mateo-finance** (herramientas como `get_account_summary`, `get_transactions`, `get_spending_summary`, `get_balances`, `get_upcoming_payments`, etc.).

Copia y pega las frases de abajo tal como están, o adáptalas (fechas, montos, categorías).

## Lo que Mateo **no** hace

- **No mueve plata**: no transfiere, no paga cuentas, no carga tu tarjeta ni ejecuta operaciones en el banco.
- **No pide ni guarda claves bancarias en el chat**; para conectar bancos usa el enlace seguro de Mateo Finance.
- **No recomienda** inversiones, acciones, fondos, criptomonedas, instrumentos financieros ni **créditos o productos bancarios específicos**.
- **No reemplaza** un asesor financiero, contador o abogado: la información es **descriptiva** sobre **tus** movimientos y saldos.
- Los totales van **por moneda** (CLP, USD, …); no se mezclan monedas en un solo número.

Si pides algo de la lista anterior, el asistente debe explicar el límite y ofrecerte solo análisis de tus propios datos (por ejemplo, cuánto gastaste o qué vence pronto).

## Preguntas listas para copiar y pegar

### 1. Resumen del mes e ingreso real

En Mateo, **ingreso real** y **gasto** usan solo movimientos tipo `expense` y `real_income`. Quedan **fuera** traspasos entre cuentas propias (`own_transfer`), giros de línea (`credit_line_draw`) y pagos de deuda (`debt_payment`), para que el resumen no se infle.

```
Dame mi resumen de cuentas: saldos actualizados, gastos de los últimos 7 días y qué debería revisar hoy.
```

```
¿Cuánto llevo de ingreso real y de gastos este mes en pesos chilenos, sin contar traspasos entre mis cuentas ni giros de línea?
```

```
Compara mi gasto total de este mes con el mes pasado (solo gasto real, misma moneda) y dime si subí o bajé y en qué proporción.
```

```
Resume mi semana: ingresos reales, gastos y los tres comercios donde más gasté.
```

**Herramientas típicas:** `get_account_summary` (preferida), o `get_transactions` + `get_spending_summary` con filtro `type` en gasto/ingreso real.

---

### 2. Gastos por categoría y comercios

```
Muéstrame en qué gasté este mes por categoría y un gráfico simple en CLP. Incluye "Sin categoría" si hay movimientos pendientes.
```

```
¿En qué categorías gasté más que el mes pasado? Compara totales por categoría entre los dos meses.
```

```
¿Cuánto gasté en supermercado y restaurantes este mes? Lista los comercios con más movimientos en esas categorías.
```

```
Top 10 comercios donde más gasté en los últimos 30 días, con monto total por comercio.
```

**Herramientas típicas:** `get_account_summary`, `get_spending_summary` (si está disponible), `get_transactions` con `period_from` / `period_to` y agrupación por categoría o comercio.

---

### 3. Tarjetas de crédito

```
¿Cuánto debo en total en mis tarjetas de crédito hoy y cuánto cupo me queda disponible, por tarjeta y por moneda?
```

```
Lista mis movimientos de tarjeta de crédito de este mes y separa compras en cuotas vs. compras en un pago si se distingue en los datos.
```

```
¿Qué saldo o facturación muestra mi tarjeta del Banco de Chile (o la que nombre) y cuándo se actualizó por última vez?
```

```
Resume mis productos de crédito: tarjetas, líneas y créditos de consumo, con deuda y cupo disponible.
```

**Herramientas típicas:** `get_balances` (productos `credit_card`, `credit_line`, `consumer_loan`), `get_transactions` filtrando por banco o producto.

---

### 4. Presupuesto y próximos pagos

```
¿Qué pagos vencen en los próximos 7 días? Muéstrame fecha, producto y monto por moneda.
```

```
¿Hay algo que venza esta semana en tarjetas o créditos que deba tener presente?
```

```
Con lo que llevo gastado este mes por categoría, ¿en qué rubros voy más alto que el mes anterior? (solo descriptivo, sin recomendarme productos.)
```

```
Dame mis próximos pagos de los próximos 14 días y un resumen corto de saldos para ver si tengo liquidez en cuenta corriente.
```

**Herramientas típicas:** `get_upcoming_payments` con `days`, `get_account_summary`, `get_spending_summary` o `get_transactions` para comparar meses.

---

### 5. Revisión de movimientos y alertas

```
Busca cobros duplicados o muy parecidos en los últimos 30 días (mismo comercio y monto similar en pocos días).
```

```
¿Hay gastos inusuales este mes respecto de mis últimos dos meses? Menciona montos y comercios, sin recomendarme invertir ni pedir créditos.
```

```
¿Qué suscripciones o cargos recurrentes ves en mis movimientos de los últimos 90 días? Agrúpalos por comercio.
```

```
Tengo movimientos sin clasificar: muéstrame cuántos son, el monto total por moneda y ayúdame a clasificarlos.
```

```
¿Cuándo fue la última sincronización de mis bancos y hubo algún problema de conexión?
```

**Herramientas típicas:** `get_transactions`, `get_pending_classification`, `get_change_summary`, `classify_pending` / `list_categories` (clasificar solo con confirmación del usuario).

---

## Otras preguntas útiles (clasificación, metas, sincronización)

```
Ayúdame a clasificar mis movimientos pendientes, agrupados por comercio, y confirma antes de guardar.
```

```
Quiero definir una meta de ahorro: [monto] [moneda] para [mes/año]. Guárdala cuando estemos de acuerdo.
```

```
¿Puedes sincronizar de nuevo mi banco [nombre]? (Solo si yo lo pido; hay límite de 2 sincronizaciones manuales por día.)
```

```
Pásame el enlace para conectar otro banco en Mateo Finance.
```

**Herramientas típicas:** `get_pending_classification`, `classify_pending`, `set_financial_goal` (si existe), `trigger_sync`, `get_onboarding_link`.

---

## Para el asistente (cuándo cargar esta guía)

- Usuario pregunta **"qué puedo preguntar"**, **"dame ejemplos"** o **"cómo te uso"**: resume en pocas líneas lo que sí hace Mateo, recuerda lo que **no** hace, y ofrece **2 o 3 bloques** de preguntas copiables según lo que le interese (resumen, categorías, tarjetas, pagos, alertas).
- Tras el onboarding, sugiere **una** pregunta de ejemplo acorde a `attention` (por ejemplo clasificar si hay pendientes, o pagos si vencen pronto).
- Para datos concretos, **no inventes**: usa `mateo-account-briefing` primero y luego la herramienta que corresponda en `references/tools.md`.