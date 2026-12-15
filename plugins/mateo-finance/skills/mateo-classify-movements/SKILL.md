---
name: mateo-classify-movements
description: Ayuda al usuario a clasificar los movimientos bancarios sin categoría de Mateo Finance y a confirmar los clasificados automáticamente. Úsala cuando haya movimientos "sin clasificar" o "Sin categoría" (siempre es prioridad uno antes de otros análisis), o cuando el usuario pida categorizar, corregir una categoría o ordenar sus datos.
---

# Clasificar movimientos (prioridad uno)

Los movimientos sin clasificar distorsionan todos los análisis. Por eso se atienden **antes** que cualquier otro análisis. Esta skill ordena el proceso y exige confirmación del usuario antes de escribir.

## 1. Detectar y listar

1. Obtén el conteo desde `attention.pending_classification` de `get_account_summary` o desde `change_summary.pending_classification` de cualquier respuesta. Si es 0, dilo y ofrece revisar los `auto_classified` (paso 6).
2. Lista los movimientos pendientes, en este orden de preferencia:
   - `get_pending_classification` (paginado), si existe;
   - `get_transactions` con el filtro de estado `unclassified` si el servidor lo ofrece;
   - en último caso `get_transactions` de los últimos 30 días y filtra en tu lado los `classification_status` = `unclassified` (pagina hasta cubrir `total`).
3. Obtén las categorías con `list_categories` (12 por defecto más las del usuario).

## 2. Agrupar y proponer

- Agrupa por `merchant` (o por `description` normalizada si no hay comercio). Muestra por grupo: comercio, cantidad de movimientos, monto total **por moneda**, rango de fechas y ejemplo de glosa.
- Ordena de mayor monto a menor y trabaja por tandas de unos 10 grupos para no abrumar.
- Propón una categoría por grupo, solo si es razonable por el comercio. Si dudas, pregunta. No inventes comercios.
- Revisa el `type`: transferencias propias, giros de línea de crédito y pagos de deuda no son gasto real. Si un movimiento parece de ese tipo (por ejemplo "pago tarjeta"), propón el `type` correcto en vez de una categoría de gasto, y pídelo confirmar.

## 3. Confirmar antes de escribir

Presenta una tabla "comercio → categoría propuesta" y pregunta "¿Guardo estos cambios?". **No llames herramientas de escritura hasta que el usuario confirme** (puede aceptar todo, corregir filas o descartar algunas). Si corrige, actualiza la propuesta y vuelve a mostrarla.

## 4. Guardar

- Para muchos movimientos: `classify_pending` con `items` (hasta 100 por llamada) con `transaction_id`, `category_id` y `type` solo cuando corresponda cambiarlo. Divide en lotes de 100.
- Para un comercio recurrente: `update_category` con `apply_to_merchant` = true sobre un movimiento del comercio, solo si el usuario quiere que se aplique siempre a ese comercio.
- Si el usuario necesita una categoría que no existe, ofrécela y crea con `create_category` (una vez confirmado el nombre).
- Si una llamada falla en parte, informa qué quedó guardado y qué no; no reintentes en silencio.

## 5. Verificar

Tras guardar, vuelve a consultar el conteo de pendientes (`change_summary` de la última respuesta o una nueva consulta). Informa: "Clasifiqué N movimientos; quedan M sin clasificar". Si quedan, ofrece la siguiente tanda.

## 6. Confirmar los automáticos

Cuando no queden pendientes, ofrece revisar los `auto_classified` (los categorizó el sistema, el usuario aún no los confirmó): muestra los de mayor monto o los que parezcan dudosos y pregunta si están bien. Los que confirme o corrija quedan como `confirmed` o `corrected` (usa `classify_pending` o `update_category` como en el paso 4).

## Reglas

- Escribir cambia los datos del usuario: solo con confirmación explícita, y solo lo que él aprobó.
- No clasifiques "a ojo" montos relevantes sin preguntar.
- No mezcles monedas en los totales.
- Al terminar, vuelve a la skill `mateo-account-briefing` para actualizar el resumen y los gráficos con los datos ya ordenados.
