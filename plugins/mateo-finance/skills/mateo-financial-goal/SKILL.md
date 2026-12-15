---
name: mateo-financial-goal
description: Define, guarda y sigue la meta de dinero del usuario en Mateo Finance (ahorrar, pagar una deuda, juntar un monto para una fecha). Úsala cuando el resumen de cuenta indique que no hay meta definida, cuando el usuario mencione un objetivo financiero, o cuando quiera ver su avance respecto de la meta.
---

# Meta financiera del usuario

Tener una meta permite que cada resumen tenga propósito. Esta skill pide la meta si falta, la guarda y la usa para dar contexto, sin dar asesoría de inversión.

## 1. Revisar si ya hay meta

Lee `goal` del resumen de cuenta (`get_account_summary`, ver skill `mateo-account-briefing`):

- `status` = `defined`: muestra la meta en una línea (qué, monto, moneda, fecha) y úsala en el paso 4. No la vuelvas a pedir.
- `status` = `missing` (o no hay herramienta de resumen): pasa al paso 2.
- Si el usuario ya contó una meta en esta conversación, no la repitas: pasa al paso 3.

## 2. Pedir la meta (una sola vez)

Haz una pregunta amable y concreta, sin presionar (si el usuario dice que no quiere, respétalo y no insistas en esa conversación):

"Para que tus resúmenes tengan un norte, ¿qué quieres lograr con tu dinero? Por ejemplo, ahorrar para algo, pagar una deuda, armar un fondo de emergencia. Si puedes, dime: **qué**, **cuánto** (monto y moneda) y **para cuándo**."

Acepta metas parciales (solo la descripción, sin monto o sin fecha): monto, moneda y fecha son opcionales. No inventes datos que el usuario no dio. Si da un monto sin moneda, pregunta la moneda.

## 3. Guardar con confirmación

1. Repite la meta tal como la guardarás (descripción, monto, moneda, fecha) y pide confirmación.
2. Con la confirmación, llama `set_financial_goal` con `description` y, si existen, `target_amount`, `currency` y `target_date` (fecha en formato AAAA-MM-DD).
3. Informa el resultado: "Guardé tu meta". Si el usuario pide cambiarla o borrarla, usa la misma herramienta para actualizar o limpiar (con su confirmación).
4. Si la herramienta `set_financial_goal` **no está disponible**, mantén la meta solo durante esta conversación y dilo con claridad: "Por ahora no puedo guardarla en tu cuenta de Mateo Finance, así que la usaré solo en esta conversación". No afirmes que quedó guardada.

## 4. Relacionar los resúmenes con la meta

Cuando la meta tiene monto y fecha, en los resúmenes añade un párrafo breve y factual:

- Cuánto falta (monto objetivo menos lo que el usuario indique que lleva; si no sabes el avance, pregúntalo o usa el saldo de la cuenta que él señale como destinada a la meta).
- Cuánto tendría que apartar por mes o por semana hasta la fecha (cálculo simple, por moneda).
- Qué categorías de gasto de los últimos 7 días podría revisar para acercarse a la meta.

## Límites

- Esto es orden y seguimiento, no asesoría financiera: no recomiendes instrumentos de inversión, créditos ni productos específicos.
- No mezcles monedas; si la meta está en una moneda y los saldos en otra, dilo y no conviertas sin una tasa dada por el usuario.
- Trata la meta como dato personal: no la compartas fuera de la conversación.
