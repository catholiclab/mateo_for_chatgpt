# mateo_for_chatgpt

Plugin de **Mateo Finance** para ChatGPT (y Codex): un paquete que instala de una vez las **skills** y la **conexión MCP** (app) de Mateo Finance, para que el asistente de IA del usuario revise sus finanzas personales en Chile.

> Estado: v0.1.0, listo para preparar el envío al directorio público de ChatGPT. Beta cerrada por invitación. Ver [docs/SUBMISSION.md](docs/SUBMISSION.md) para el checklist de envío.

## Español

### Qué es

[Mateo Finance](https://mateofinance.com) es un servicio de finanzas personales "AI-first": el usuario conecta sus bancos (acceso **solo lectura**) y usa su propio asistente de IA para consultar saldos, movimientos y resúmenes. Este repositorio contiene el plugin que empaqueta:

- **Conexión MCP** a `https://app.mateofinance.com/mcp` (streamable HTTP, OAuth con registro dinámico de clientes).
- **5 skills** en español de Chile:

| Skill | Para qué |
| --- | --- |
| `mateo-finance-guide` | Onboarding: qué se puede hacer y cómo están ordenados los datos |
| `mateo-account-briefing` | **Siempre primero**: contexto de la cuenta, saldos, gastos de 7 días y gráfico por categoría |
| `mateo-classify-movements` | Prioridad uno: clasificar movimientos sin categoría con el usuario |
| `mateo-financial-goal` | Pedir y guardar la meta de dinero del usuario |
| `mateo-proactive-updates` | Resúmenes periódicos con tareas programadas de ChatGPT |

### Qué puedo preguntar (ejemplos para copiar y pegar)

Mateo es **solo lectura e informativo**: resume **tus** saldos y movimientos, no mueve plata, no paga cuentas y **no** recomienda inversiones ni créditos. Los gastos e ingresos “reales” excluyen traspasos entre tus cuentas y giros de línea.

Guía completa en la skill `mateo-finance-guide`: [`plugins/mateo-finance/skills/mateo-finance-guide/references/que-puedo-preguntar.md`](plugins/mateo-finance/skills/mateo-finance-guide/references/que-puedo-preguntar.md).

| Caso de uso | Ejemplo (copia y pega) |
| --- | --- |
| Resumen del mes e ingreso real | `¿Cuánto llevo de ingreso real y de gastos este mes en CLP, sin contar traspasos entre mis cuentas ni giros de línea?` |
| Gastos por categoría y comercios | `Muéstrame en qué gasté este mes por categoría y compáralo con el mes pasado.` |
| Tarjetas de crédito | `¿Cuánto debo en mis tarjetas hoy y cuánto cupo me queda, por tarjeta y moneda?` |
| Presupuesto y próximos pagos | `¿Qué pagos vencen en los próximos 7 días?` |
| Movimientos y alertas | `Busca cobros duplicados o muy parecidos en los últimos 30 días y muéstrame suscripciones recurrentes.` |

### Cómo instalarlo

1. **Directorio público de ChatGPT** (cuando esté publicado): buscar "Mateo Finance" en Plugins e instalar; se agregan las skills y la conexión. Estado del envío: ver [docs/SUBMISSION.md](docs/SUBMISSION.md).
2. **ZIP personal** (disponible hoy): ejecutar `scripts/build_zip.sh` y subir `release/mateo-finance-0.1.0.zip` desde Plugins → subir plugin. Un admin de workspace también puede importar este repositorio como marketplace desde Admin → Plugins.
3. **Conexión manual del MCP**, sin plugin: seguir los pasos de <https://app.mateofinance.com/instalar> (ChatGPT, Claude y Grok Bot) con la URL `https://app.mateofinance.com/mcp`.

Mateo Finance está en **beta cerrada**: se necesita una invitación para entrar.

### Qué datos expone

Al autorizar la conexión (alcances `finance.read` y `categories.write`), el asistente puede leer: saldos por producto bancario, movimientos (fecha, monto, moneda, glosa, comercio, tipo, categoría), pagos próximos, categorías, reportes de sincronización y el análisis de IA. Puede escribir solo categorías (clasificar movimientos o crear categorías) y, cuando el servidor lo habilite, la meta financiera. **Nunca** mueve dinero ni se piden claves bancarias en el chat. Detalle en [PRIVACY.md](PRIVACY.md) y en <https://mateofinance.com/privacidad>.

### Desarrollo

```bash
python3 scripts/validate.py          # valida plugin.json, mcp.json, skills, iconos, marketplaces
bash scripts/build_zip.sh            # ZIP de envío en release/ (ignorado por git)
python3 scripts/sync_codex_compat.py # regenera .codex-plugin/ y .mcp.json desde los archivos portables
python3 scripts/make_placeholder_icons.py  # iconos provisorios (reemplazar por el logo oficial)
```

Estructura:

```
.agents/plugins/marketplace.json     marketplace del repo (ChatGPT/Codex)
.claude-plugin/marketplace.json      marketplace compatible con Claude
plugins/mateo-finance/
  plugin.json                        manifiesto portable (Agent Plugins) + extensions.com.openai
  mcp.json                           conexión MCP + OAuth
  .codex-plugin/plugin.json, .mcp.json   copia de compatibilidad Codex (generada)
  skills/<skill>/SKILL.md (+ references/)
  assets/                            iconos (PLACEHOLDER)
docs/SUBMISSION.md                   checklist del directorio público
scripts/                             validate.py, build_zip.sh, sync_codex_compat.py, make_placeholder_icons.py
```

Licencia: [MIT](LICENSE). Soporte: <soporte@mateofinance.com> ([SUPPORT.md](SUPPORT.md)).

## English

**Mateo Finance for ChatGPT** is a plugin (skills + remote MCP connection) for [Mateo Finance](https://mateofinance.com), an AI-first personal-finance service for Chile. Users connect their banks (read-only) and talk to their own AI assistant about balances, transactions and spending.

- **MCP**: `https://app.mateofinance.com/mcp` (streamable HTTP, OAuth with dynamic client registration; scopes `finance.read`, `categories.write`).
- **Skills** (Spanish, Chile): guide/onboarding (includes copy-paste example prompts in `mateo-finance-guide/references/que-puedo-preguntar.md`), account briefing (always first: balances, last-7-days spending, simple category chart), classify uncategorized transactions (priority one), financial goal, and scheduled updates.
- **Install**: public ChatGPT plugin directory (once approved), personal ZIP (`scripts/build_zip.sh` → `release/mateo-finance-0.1.0.zip`), or manual MCP connection at <https://app.mateofinance.com/instalar>.
- **Closed beta**, invite-only. Informational only, not financial advice. The assistant never moves money and bank passwords are never requested in chat.
- **Data exposed**: balances, transactions (date, amount, currency, description, merchant, type, category), upcoming payments, categories, sync reports and the AI analysis; write access is limited to categories (and the financial goal when enabled). See [PRIVACY.md](PRIVACY.md).
- **Submission checklist** for the public directory: [docs/SUBMISSION.md](docs/SUBMISSION.md).

License: MIT. Support: <soporte@mateofinance.com>.
