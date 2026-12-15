# Envío al directorio público de ChatGPT: checklist

Revisado contra la documentación de OpenAI el **2026-12-14**:
[Package your plugin](https://developers.openai.com/plugins/build/plugins) ·
[Build skills](https://developers.openai.com/plugins/build/skills) ·
[Plugin architecture](https://developers.openai.com/plugins/concepts/plugins) ·
[Submit plugins](https://developers.openai.com/plugins/deploy/submission) ·
[Remote MCP review](https://developers.openai.com/plugins/deploy/app-review) ·
[MCP Events](https://developers.openai.com/plugins/build/mcp-events).
La documentación cambia seguido: volver a verificar antes de enviar.

Leyenda: ✅ listo en el repo · 🧑 tarea del dueño (cuentas, portal, decisiones) · 🖥️ tarea del servidor MCP / sitio · ⏳ bloqueada por otra cosa.

## 1. Artefacto ZIP

| Estado | Ítem |
| --- | --- |
| ✅ | Formato portable Agent Plugins: `plugin.json` (con `$schema`) y `mcp.json` en la **raíz del ZIP**, `skills/`, `assets/` |
| ✅ | `scripts/build_zip.sh` genera `release/mateo-finance-0.1.0.zip`, sin secretos, reproducible, con verificación de layout |
| ✅ | Sin hooks ni `.app.json`/`apps` (no se pueden enviar al directorio público) |
| ✅ | Exactamente 1 servidor MCP declarado (`mateo-finance`) |
| ✅ | `name` kebab-case, `version` semver, ≤ 25 keywords, `license` MIT |
| ✅ | Skills con front matter `name` + `description`, validadas por `scripts/validate.py` |
| ✅ | Copia de compatibilidad `.codex-plugin/plugin.json` + `.mcp.json` (solo en el repo y en el ZIP opcional `WITH_CODEX_COMPAT=1`; OpenAI ignora la copia cuando existe `extensions.com.openai`) |
| 🧑 | Subir el ZIP: Plugins → *Upload new or existing plugin* y elegir la identidad de desarrollador verificada |
| 🧑 | Subir un ZIP nuevo con versión nueva (`plugin.json` → `version`) cada vez que cambien metadatos o skills; los cambios del MCP se detectan solos |

## 2. Cuenta, identidad y permisos

| Estado | Ítem |
| --- | --- |
| 🧑 | **Verificación de organización** en el OpenAI Platform Dashboard (individual o empresa) con el nombre bajo el que se publicará. Se exige en la revisión: publicar con identidad no verificada = rechazo. Recomendado: verificación de empresa con CatholicLab SpA cuando esté constituida (hoy `developerName` = "CatholicLab"; el directorio usa el nombre de la identidad verificada) |
| 🧑 | Permiso **`api.apps.write`** (y `api.apps.read` para ver borradores). Los owners de la organización ya lo tienen; otros miembros necesitan un rol |
| 🧑 | Usar un proyecto con **residencia de datos global**: los proyectos con residencia UE **no pueden** enviar plugins con MCP |
| 🧑 | Decidir países de disponibilidad (`publication.countries`; hoy `["CL"]`) |

## 3. Servidor MCP (remoto, público)

| Estado | Ítem |
| --- | --- |
| ✅ | URL fija HTTPS `https://app.mateofinance.com/mcp`, streamable HTTP, en `mcp.json` |
| ✅ | OAuth declarado en `mcp.json`: `authorizationUrl`, `tokenUrl`, `registrationUrl`, `client.mode: "dcr"`, `baseScopes` (OpenAI exige las URLs aunque el servidor publique metadatos) |
| ⏳🖥️ | **Metadatos OAuth coherentes con el dominio**: al 2026-12-15 `APP_BASE_URL` de producción sigue en `https://mateofinance.com`, así que `https://app.mateofinance.com/.well-known/oauth-authorization-server` y `/.well-known/oauth-protected-resource` todavía anuncian issuer y recurso en `mateofinance.com`. Debe quedar todo en `https://app.mateofinance.com` (issuer, resource, endpoints) antes de enviar; verificarlo con curl |
| 🖥️ | **Desafío de dominio**: el portal muestra un token; servirlo como texto plano (solo el token, sin JSON) en `https://app.mateofinance.com/.well-known/openai-apps-challenge`. Hoy responde 404. Idea: variable de entorno `OPENAI_APPS_CHALLENGE_TOKEN` y una ruta que la devuelva |
| 🖥️ | **Anotaciones de herramientas** correctas en el servidor (ver tabla más abajo). Se importan al escanear y la justificación no las sobreescribe |
| 🖥️ | Alcance de **perfil/meta**: confirmar el nombre del scope nuevo del PR paralelo (TODO) y agregarlo a `baseScopes` cuando exista; hoy solo `finance.read` y `categories.write` |
| 🖥️ | Herramientas nuevas (`get_account_summary`, `set_financial_goal`, `get_pending_classification`, `get_spending_summary`) desplegadas **antes** del escaneo; los casos de prueba y las skills las usan, con respaldo si no existen |
| 🖥️ | Auditar respuestas: devolver solo lo necesario. La revisión rechaza respuestas con identificadores internos (sesión, traza, IDs de cuenta interna), timestamps innecesarios, logs o secretos. `transaction_id`/`product_id` son necesarios para clasificar; documentarlo |
| 🖥️ | `instructions` del servidor MCP: se escanean y revisan con las herramientas; mantenerlas coherentes con las skills (primero resumen, pendientes primero, nunca pedir claves) |
| 🖥️ | Sin API keys, bearer fijos ni `headers` en el servidor declarado (no se admiten en envíos públicos) |
| 🖥️ | Estabilidad: la revisión conecta con la cuenta de prueba; el endpoint debe estar disponible y sin allowlist/IP privada |

### Anotaciones por herramienta (propuesta)

`readOnlyHint` = no modifica nada; `destructiveHint` = puede causar resultados irreversibles; `openWorldHint` = accede a internet abierto o terceros externos (aquí: **false** en todas, el alcance es la cuenta privada del usuario).

| Herramienta | readOnlyHint | destructiveHint | openWorldHint | Nota para la justificación |
| --- | --- | --- | --- | --- |
| get_account_summary, get_change_summary, get_balances, get_transactions, get_pending_classification, get_spending_summary, get_upcoming_payments, list_categories, get_usage_guide, get_account_profile | true | false | false | Solo lectura de la cuenta del usuario |
| get_onboarding_link | true* | false | false | *Solo devuelve un enlace; si genera un token en servidor, marcar `false` y justificarlo |
| create_category | false | false | false | Crea un dato reversible (la categoría se puede cambiar) |
| update_category, classify_pending | false | false | false | Cambian la categoría de movimientos; reversible re-clasificando. Si se decide que sobrescribir categorías confirmadas es destructivo, marcar `true` y explicar |
| set_financial_goal | false | true* | false | *Si permite borrar la meta, es un borrado; declarar y explicar la confirmación previa de la skill |
| trigger_sync | false | false | false | Encola un trabajo (limitado a 2 por día); no modifica datos del usuario salvo importar movimientos |

## 4. Páginas públicas y metadatos de listado

| Estado | Ítem |
| --- | --- |
| ✅ | `websiteURL` https://mateofinance.com, `privacyPolicyURL` /privacidad, `termsOfServiceURL` /terminos, `supportURL` /instalar (todas HTTPS; las 4 son obligatorias para revisión MCP) |
| 🖥️🧑 | Las URLs deben responder (hoy /privacidad, /terminos e /instalar dan 200) y **identificar al mismo publicador** de la identidad verificada |
| 🖥️🧑 | `supportURL` debe ser una página de **soporte al cliente**: /instalar es una guía de instalación. Recomendado crear `/soporte` con contacto soporte@mateofinance.com y actualizar `plugin.json` |
| 🧑 | La política de privacidad debe declarar **todas** las categorías de datos que devuelven las herramientas (saldos, movimientos, comercios, metas, análisis de IA) y su finalidad; ligado a la aprobación de la política de datos y retención (MF-8) |
| ✅ | `displayName` ≤ 30, `shortDescription` ≤ 30 (29), `longDescription` ≤ 4000, `developerName` ≤ 80, `defaultPrompt` 3 de ≤ 128 sin @menciones, colores #RRGGBB |
| 🧑 | Confirmar la **categoría** (`interface.category`, hoy "Finance"): debe ser un título de categoría que exista en el panel |
| 🧑 | Idioma: la documentación indica mantener el **texto base del listado en inglés** y traducciones en `publication.translations`. Este repo usa español en el texto base (decisión de producto, mercado chileno) y deja `en-US` en traducciones. Si el panel rechaza o muestra mal el español, invertir: base en inglés y `es-CL` como traducción |

## 5. Íconos y capturas

| Estado | Ítem |
| --- | --- |
| ✅ | `logo`, `logoDark`, `composerIcon`, `composerIconDark` PNG cuadrados (512/256 px) referenciados desde `./assets/` |
| 🧑 | **Reemplazar los iconos PLACEHOLDER** por el logo oficial (PNG/JPEG/WebP/SVG, cuadrado, 48–4096 px, ≤ 5 MiB). Luego borrar `assets/.placeholder` y subir `STRICT=1 scripts/build_zip.sh` |
| 🧑 | Capturas / pantallazos del flujo en ChatGPT si el portal las pide para el listado (preparar con datos de ejemplo, nunca reales) |

## 6. Información de revisión

| Estado | Ítem |
| --- | --- |
| ✅ | 5 casos positivos y 3 negativos en `extensions.com.openai.review.test_cases` (se importan; quedan de solo lectura en el portal) |
| ⏳🖥️ | Los casos positivos usan herramientas nuevas: reejecutarlos con la cuenta de prueba cuando el PR del MCP esté desplegado y ajustar `tools_triggered` a los nombres reales |
| 🧑 | **Video de recorrido** (`review.demo_recording_url`): grabar los casos de prueba y agregar la URL accesible al `plugin.json` (hoy falta; `validate.py` avisa) |
| 🧑🖥️ | **Cuenta de prueba para el revisor** (ingresada en el panel, nunca en el ZIP): usuario dedicado con **datos de ejemplo** (no reales), sin MFA, sin códigos por correo/SMS ni magic links, que funcione de inmediato fuera de redes privadas. Mateo Finance es beta cerrada: crear la invitación/cuenta demo y precargarla con productos, movimientos (incluidos algunos sin clasificar), categorías y una meta vacía o definida según los casos. Como el revisor no puede conectar un banco real, la cuenta debe venir con datos sembrados |
| ✅ | `review.commerce: false` con descripción |
| 🧑 | Notas de versión (`publication.release_notes`, ya incluidas para 0.1.0) |
| 🧑 | Aceptar las atestaciones de políticas al enviar y revisar las [guías de plugins](https://developers.openai.com/plugins/) |

## 7. Después de la aprobación

- 🧑 Pulsar **Publish** (aprobar no publica solo). Cambios de herramientas del MCP: se escanean a diario o con *Rescan*; cambios de skills/metadatos: nuevo ZIP + nueva revisión.
- 🖥️ No se puede cambiar el **origen** del MCP (`scheme`, host, puerto) entre versiones: si se cambia de dominio, hay que crear otro plugin. El origen del MCP es `https://app.mateofinance.com` (la web pública, privacidad, términos y soporte quedan en `https://mateofinance.com`). Dejarlo definitivo antes de enviar.
- 🧑 Avisar a press@openai.com antes de cualquier anuncio público del lanzamiento.

## 8. Eventos MCP (no incluidos en esta versión)

El servidor puede soportar MCP Events por webhook (`events/list`, `events/subscribe`, `events/unsubscribe`; capability `events`). La skill `mateo-proactive-updates` lo declara **planificado, no disponible**. Cuando se implemente (`sync.completed`, `payment.due_soon`, `bank.connection_issue`), actualizar la skill y subir un ZIP nuevo.

## Hallazgos de la documentación que cambiaron el formato respecto del encargo

1. `onboardingSkill` es una **ruta** (`./skills/mateo-finance-guide/SKILL.md`), no el nombre de la skill.
2. `shortDescription` y `displayName` están limitados a **30 caracteres**; `defaultPrompt` a 128 por prompt.
3. El `mcp.json` de un envío público **debe** incluir `authorizationUrl`, `tokenUrl` y (para DCR) `registrationUrl`, además de `client.mode`; con DCR `client` solo lleva `mode`.
4. El ZIP tiene `plugin.json` en la raíz (no dentro de una carpeta ni dentro de `plugins/`).
5. Si existe `extensions.com.openai` en el `plugin.json` raíz, OpenAI **ignora** `.codex-plugin/plugin.json` (no se mezclan). La copia Codex solo sirve a hosts que no entienden el formato portable.
6. Los casos de prueba (5 positivos y 3 negativos exactos), `review` y `publication` pueden ir en el `plugin.json`; credenciales e instrucciones del revisor **no** (se rechazan `test_credentials` y `reviewer_instructions`).
7. Los ZIP con `apps`/`.app.json` o hooks no se pueden enviar; no es posible agregar un MCP a un plugin ya publicado solo con skills: el MCP debe ir en el primer ZIP.
8. El texto base del listado debe ir en inglés según la documentación (ver sección 4).
