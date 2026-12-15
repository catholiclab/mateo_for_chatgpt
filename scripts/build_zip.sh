#!/usr/bin/env bash
# Construye el ZIP de envío del plugin en release/ (plugin.json queda en la raíz del ZIP).
#
#   scripts/build_zip.sh                    # ZIP portable (recomendado para el envío)
#   WITH_CODEX_COMPAT=1 scripts/build_zip.sh  # agrega .codex-plugin/ y .mcp.json
#   STRICT=1 scripts/build_zip.sh           # los avisos de validate.py también fallan
#
# Excluye: .placeholder, .DS_Store, __pycache__, release/. No incluye secretos
# (validate.py los busca antes de empaquetar). No necesita el binario zip.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ "${STRICT:-0}" = "1" ]; then
  python3 scripts/validate.py --strict
else
  python3 scripts/validate.py
fi

python3 - <<'PY'
import hashlib, json, os, zipfile
from pathlib import Path

root = Path(".").resolve()
plugin = root / "plugins" / "mateo-finance"
meta = json.loads((plugin / "plugin.json").read_text(encoding="utf-8"))
name, version = meta["name"], meta["version"]
with_codex = os.environ.get("WITH_CODEX_COMPAT") == "1"

skip_names = {".placeholder", ".DS_Store"}
skip_dirs = {"__pycache__"}
if not with_codex:
    skip_dirs.add(".codex-plugin")
    skip_names.add(".mcp.json")

out_dir = root / "release"
out_dir.mkdir(exist_ok=True)
suffix = "-codex-compat" if with_codex else ""
out = out_dir / f"{name}-{version}{suffix}.zip"
if out.exists():
    out.unlink()

files = []
for f in sorted(plugin.rglob("*")):
    rel = f.relative_to(plugin)
    if not f.is_file() or f.name in skip_names or any(p in skip_dirs for p in rel.parts):
        continue
    files.append((f, rel.as_posix()))

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f, rel in files:
        info = zipfile.ZipInfo(rel, date_time=(2026, 1, 1, 0, 0, 0))  # reproducible
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        z.writestr(info, f.read_bytes())

with zipfile.ZipFile(out) as z:
    names = z.namelist()
    assert "plugin.json" in names and "mcp.json" in names, "plugin.json/mcp.json deben estar en la raíz"
    assert any(n.startswith("skills/") and n.endswith("/SKILL.md") for n in names), "faltan skills"
    assert not any(n.startswith("plugins/") for n in names), "layout incorrecto: la raíz del ZIP es el plugin"

sha = hashlib.sha256(out.read_bytes()).hexdigest()
print(f"ZIP: {out.relative_to(root)}  ({out.stat().st_size} bytes, {len(files)} archivos)")
print(f"sha256: {sha}")
for _, rel in files:
    print("  ", rel)
PY
