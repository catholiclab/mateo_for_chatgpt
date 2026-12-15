#!/usr/bin/env python3
"""Valida el plugin mateo-finance antes de empaquetar/enviar.

Comprueba plugin.json, mcp.json, skills (SKILL.md), iconos, marketplaces, copia
de compatibilidad Codex y que no haya secretos. Solo usa la biblioteca estándar.

  python3 scripts/validate.py            # errores => exit 1; avisos => exit 0
  python3 scripts/validate.py --strict   # los avisos también fallan (para el envío final)

Los límites vienen de la documentación de OpenAI (developers.openai.com/plugins/
deploy/submission, "Manifest fields"), revisada el 2026-12-14.
"""
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "mateo-finance"
errors, warnings = [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        err(f"falta {path.relative_to(ROOT)}")
    except json.JSONDecodeError as e:
        err(f"{path.relative_to(ROOT)}: JSON inválido ({e})")
    return None


def https_url(value, label, maxlen=1024):
    if not isinstance(value, str) or not value.startswith("https://"):
        err(f"{label}: debe ser una URL https:// (valor: {value!r})")
    elif len(value) > maxlen:
        err(f"{label}: más de {maxlen} caracteres")
    elif "@" in value.split("/")[2]:
        err(f"{label}: no puede llevar credenciales")


def need_str(obj, key, label, maxlen=None, required=True):
    v = obj.get(key)
    if v is None or v == "":
        if required:
            err(f"{label}.{key} es obligatorio")
        return None
    if not isinstance(v, str):
        err(f"{label}.{key} debe ser texto")
        return None
    if maxlen and len(v) > maxlen:
        err(f"{label}.{key}: {len(v)} caracteres (máximo {maxlen})")
    return v


def png_size(path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


def check_icon(rel, label):
    if not isinstance(rel, str) or not rel.startswith("./"):
        err(f"{label}: ruta debe empezar con ./ (valor: {rel!r})")
        return
    p = PLUGIN / rel[2:]
    if not p.is_file():
        err(f"{label}: no existe {rel}")
        return
    if p.stat().st_size > 5 * 1024 * 1024:
        err(f"{label}: más de 5 MiB")
    if p.suffix.lower() == ".png":
        size = png_size(p)
        if not size:
            err(f"{label}: {rel} no es un PNG válido")
        else:
            w, h = size
            if w != h:
                err(f"{label}: {rel} debe ser cuadrado ({w}x{h})")
            if w < 48 or w > 4096:
                err(f"{label}: {rel} debe medir entre 48 y 4096 px ({w}x{h})")


def check_color(value, label):
    if value is not None and not re.fullmatch(r"#[0-9A-Fa-f]{6}", value):
        err(f"{label}: formato #RRGGBB (valor: {value!r})")


def check_plugin_json():
    p = load(PLUGIN / "plugin.json")
    if not p:
        return None
    if p.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json":
        err("plugin.json: $schema debe ser el esquema Agent Plugins 1.0.0")
    name = p.get("name", "")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        err("plugin.json: name debe ser kebab-case en minúsculas, máx. 64")
    if not re.fullmatch(r"\d+\.\d+\.\d+([-+][0-9A-Za-z.-]+)?", p.get("version", "")):
        err("plugin.json: version debe ser semver (por ejemplo 0.1.0)")
    need_str(p, "description", "plugin.json", 4000)
    if len(p.get("keywords", [])) > 25:
        err("plugin.json: máximo 25 keywords")
    if "skills" in p or "mcpServers" in p:
        warn("plugin.json: los paquetes portables no declaran skills/mcpServers (se descubren solos)")
    author = p.get("author") or {}
    if author.get("url"):
        https_url(author["url"], "author.url", 2048)
    ext = (p.get("extensions") or {}).get("com.openai")
    if not isinstance(ext, dict):
        err("plugin.json: falta extensions.com.openai")
        return p
    for bad in ("apps", "hooks"):
        if bad in ext:
            err(f"extensions.com.openai.{bad}: los ZIP con apps/.app.json o hooks no se pueden enviar al directorio público")
    for bad in ("test_credentials", "reviewer_instructions"):
        if bad in json.dumps(ext):
            err(f"plugin.json no puede contener {bad} (las credenciales de revisión van en el panel)")
    i = ext.get("interface")
    if not isinstance(i, dict):
        err("extensions.com.openai.interface es obligatorio")
        return p
    L = "interface"
    need_str(i, "displayName", L, 30)
    need_str(i, "shortDescription", L, 30)
    need_str(i, "longDescription", L, 4000)
    need_str(i, "developerName", L, 80)
    need_str(i, "category", L)
    for k in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
        v = need_str(i, k, L, 1024)
        if v:
            https_url(v, f"interface.{k}")
    caps = i.get("capabilities", [])
    if len(caps) > 20 or any(len(c) > 120 for c in caps):
        err("interface.capabilities: máx. 20 etiquetas de 120 caracteres")
    dp = i.get("defaultPrompt", [])
    dp = [dp] if isinstance(dp, str) else dp
    if len(dp) > 3 or len(set(dp)) != len(dp) or any(len(x) > 128 for x in dp):
        err("interface.defaultPrompt: máx. 3, únicos, 128 caracteres cada uno")
    if any("@" in x for x in dp):
        err("interface.defaultPrompt: no uses @menciones")
    check_color(i.get("brandColor"), "interface.brandColor")
    check_color(i.get("brandColorDark"), "interface.brandColorDark")
    for k in ("logo", "composerIcon"):
        if not i.get(k):
            err(f"interface.{k} es obligatorio")
    for k in ("logo", "logoDark", "composerIcon", "composerIconDark"):
        if i.get(k):
            check_icon(i[k], f"interface.{k}")
    # onboarding skill
    onb = ext.get("onboardingSkill")
    if onb:
        if not onb.startswith("./skills/") or not onb.endswith("/SKILL.md") or not (PLUGIN / onb[2:]).is_file():
            err(f"onboardingSkill debe ser la ruta ./skills/<nombre>/SKILL.md de una skill incluida (valor: {onb!r})")
    # review / publication
    review = ext.get("review", {})
    tc = review.get("test_cases", {})
    pos, neg = tc.get("positive", []), tc.get("negative", [])
    if len(pos) != 5:
        warn(f"review.test_cases.positive: {len(pos)} casos (el envío exige exactamente 5)")
    if len(neg) != 3:
        warn(f"review.test_cases.negative: {len(neg)} casos (el envío exige exactamente 3)")
    for n, c in enumerate(pos):
        for k in ("description", "prompt", "tools_triggered", "expected_behavior"):
            if not c.get(k):
                err(f"review.test_cases.positive[{n}].{k} es obligatorio")
    for n, c in enumerate(neg):
        for k in ("description", "prompt"):
            if not c.get(k):
                err(f"review.test_cases.negative[{n}].{k} es obligatorio")
    if not review.get("demo_recording_url"):
        warn("review.demo_recording_url falta (obligatorio para la revisión; agregar cuando exista el video)")
    else:
        https_url(review["demo_recording_url"], "review.demo_recording_url", 2048)
    pub = ext.get("publication", {})
    for loc, t in (pub.get("translations") or {}).items():
        if t.get("subtitle") and len(t["subtitle"]) > 30:
            err(f"translations.{loc}.subtitle: máx. 30 caracteres")
        if t.get("description") and len(t["description"]) > 4000:
            err(f"translations.{loc}.description: máx. 4000 caracteres")
    if (PLUGIN / "assets" / ".placeholder").exists():
        warn("los iconos son PLACEHOLDER (assets/.placeholder): reemplazar por el logo oficial antes de enviar")
    return p


def check_mcp_json():
    m = load(PLUGIN / "mcp.json")
    if not m:
        return None
    if m.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json":
        err("mcp.json: $schema debe ser el esquema MCP de Agent Plugins 1.0.0")
    servers = m.get("mcpServers", {})
    if len(servers) != 1:
        err(f"mcp.json: debe declarar exactamente 1 servidor MCP (hay {len(servers)})")
    for name, s in servers.items():
        L = f"mcp.json[{name}]"
        if s.get("type") != "streamable-http":
            err(f"{L}: type debe ser streamable-http")
        https_url(s.get("url"), f"{L}.url", 2048)
        if s.get("headers"):
            err(f"{L}: los envíos públicos no admiten headers")
        auth = (s.get("extensions", {}).get("com.openai", {})).get("auth")
        if not auth:
            err(f"{L}: falta extensions.com.openai.auth")
            continue
        t = auth.get("type")
        if t not in ("none", "oauth", "mixed"):
            err(f"{L}: auth.type inválido ({t!r}); API keys y bearer fijos no se admiten")
        if t in ("oauth", "mixed"):
            for k in ("authorizationUrl", "tokenUrl"):
                https_url(auth.get(k), f"{L}.auth.{k}", 2048)
            mode = (auth.get("client") or {}).get("mode")
            if mode not in ("provided", "dcr", "cimd"):
                err(f"{L}: auth.client.mode debe ser provided, dcr o cimd")
            if mode == "dcr":
                https_url(auth.get("registrationUrl"), f"{L}.auth.registrationUrl", 2048)
                if set((auth.get("client") or {}).keys()) != {"mode"}:
                    err(f"{L}: con dcr, client solo lleva mode")
            if mode == "provided" and not (auth.get("client") or {}).get("clientId"):
                err(f"{L}: client.mode=provided requiere clientId")
            for sc in auth.get("baseScopes", []) + auth.get("defaultScopes", []):
                if not str(sc).strip():
                    err(f"{L}: scope vacío")
        url = s.get("url", "")
        if any(h in url for h in ("localhost", "127.0.0.1", "ngrok")):
            err(f"{L}: la URL no puede ser local ni de pruebas")
    return m


def parse_front_matter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm


KNOWN_TOOLS = {
    "get_account_summary", "get_change_summary", "get_balances", "get_transactions",
    "get_pending_classification", "get_spending_summary", "get_upcoming_payments",
    "list_categories", "get_usage_guide", "get_account_profile", "create_category",
    "update_category", "classify_pending", "set_financial_goal", "trigger_sync",
    "get_onboarding_link",
}


def check_skills():
    skills_dir = PLUGIN / "skills"
    dirs = sorted(d for d in skills_dir.iterdir() if d.is_dir()) if skills_dir.is_dir() else []
    if not dirs:
        err("no hay skills en plugins/mateo-finance/skills/")
    for d in dirs:
        f = d / "SKILL.md"
        L = f"skills/{d.name}"
        if not f.is_file():
            err(f"{L}: falta SKILL.md")
            continue
        text = f.read_text(encoding="utf-8")
        fm = parse_front_matter(text)
        if fm is None:
            err(f"{L}/SKILL.md: falta el front matter YAML (--- ... ---)")
            continue
        if fm.get("name") != d.name:
            err(f"{L}/SKILL.md: name ({fm.get('name')!r}) debe coincidir con la carpeta ({d.name})")
        if not fm.get("description"):
            err(f"{L}/SKILL.md: falta description")
        elif len(fm["description"]) < 60:
            warn(f"{L}/SKILL.md: description muy corta; debe decir cuándo usarla")
        extra = set(fm) - {"name", "description"}
        if extra:
            warn(f"{L}/SKILL.md: campos de front matter no estándar: {sorted(extra)}")
        body = text.split("---\n", 2)[-1]
        if len(body.strip()) < 200:
            err(f"{L}/SKILL.md: cuerpo demasiado corto")
        # referencias a archivos locales: `references/x.md`
        for ref in re.findall(r"`(references/[A-Za-z0-9_./-]+)`", text):
            if not (d / ref).is_file() and not (PLUGIN / "skills" / "mateo-finance-guide" / ref).is_file():
                err(f"{L}/SKILL.md: referencia a archivo inexistente {ref}")
        for t in re.findall(r"`([a-z]+(?:_[a-z]+)+)`", text):
            if t.split("_")[0] in ("get", "set", "list", "create", "update", "classify", "trigger") and t not in KNOWN_TOOLS:
                warn(f"{L}/SKILL.md: herramienta desconocida {t}")
    return [d.name for d in dirs]


def check_marketplaces(plugin_name):
    for rel in (".agents/plugins/marketplace.json", ".claude-plugin/marketplace.json"):
        m = load(ROOT / rel)
        if not m:
            continue
        found = False
        for e in m.get("plugins", []):
            if e.get("name") != plugin_name:
                continue
            found = True
            src = e.get("source")
            path = src.get("path") if isinstance(src, dict) else src
            if not isinstance(path, str) or not path.startswith("./"):
                err(f"{rel}: source.path debe empezar con ./")
            elif not (ROOT / path[2:] / "plugin.json").is_file():
                err(f"{rel}: {path} no contiene plugin.json")
        if not found:
            err(f"{rel}: no lista el plugin {plugin_name}")


def check_codex_copy(p, m):
    cp = PLUGIN / ".codex-plugin" / "plugin.json"
    cm = PLUGIN / ".mcp.json"
    if not cp.exists() and not cm.exists():
        warn("no hay copia de compatibilidad Codex (.codex-plugin/plugin.json)")
        return
    sys.path.insert(0, str(ROOT / "scripts"))
    import sync_codex_compat  # noqa

    exp_c, exp_m = sync_codex_compat.build()
    if load(cp) != exp_c:
        err(".codex-plugin/plugin.json desactualizado: ejecutar python3 scripts/sync_codex_compat.py")
    if load(cm) != exp_m:
        err(".mcp.json desactualizado: ejecutar python3 scripts/sync_codex_compat.py")


SECRET_PATTERNS = [
    r"sk-[A-Za-z0-9]{20,}", r"AKIA[0-9A-Z]{16}", r"ghp_[A-Za-z0-9]{30,}", r"github_pat_[A-Za-z0-9_]{30,}",
    r"xox[abp]-[A-Za-z0-9-]{10,}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"whsec_[A-Za-z0-9+/=]{20,}",
    r"(?i)bearer\s+[A-Za-z0-9._-]{25,}", r"(?i)(client_secret|api[_-]?key|password)\s*[:=]\s*['\"][^'\"]{8,}",
]


def check_secrets():
    skip_dirs = {".git", "release", "__pycache__"}
    for f in ROOT.rglob("*"):
        if not f.is_file() or any(part in skip_dirs for part in f.relative_to(ROOT).parts):
            continue
        if f.suffix.lower() in (".png", ".jpg", ".zip") or f.name == "validate.py":
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pat in SECRET_PATTERNS:
            if re.search(pat, text):
                err(f"posible secreto en {f.relative_to(ROOT)} (patrón {pat[:20]}...)")


def main():
    strict = "--strict" in sys.argv
    p = check_plugin_json()
    m = check_mcp_json()
    skills = check_skills()
    if p:
        check_marketplaces(p.get("name"))
        check_codex_copy(p, m)
    check_secrets()
    for w in warnings:
        print("AVISO:", w)
    for e in errors:
        print("ERROR:", e)
    print(f"skills: {', '.join(skills)}")
    print(f"resultado: {len(errors)} errores, {len(warnings)} avisos")
    if errors or (strict and warnings):
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
