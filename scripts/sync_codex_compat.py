#!/usr/bin/env python3
"""Regenera la copia de compatibilidad Codex a partir de los manifiestos portables.

  plugins/mateo-finance/plugin.json (portable)  ->  .codex-plugin/plugin.json
  plugins/mateo-finance/mcp.json    (portable)  ->  .mcp.json

Los archivos portables son la fuente de la verdad; validate.py falla si la copia
Codex quedó desactualizada. Uso:  python3 scripts/sync_codex_compat.py
"""
import json
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugins" / "mateo-finance"


def build():
    p = json.loads((PLUGIN / "plugin.json").read_text(encoding="utf-8"))
    m = json.loads((PLUGIN / "mcp.json").read_text(encoding="utf-8"))
    ext = p["extensions"]["com.openai"]
    codex = {k: p[k] for k in ("name", "version", "description", "author", "homepage", "repository", "license", "keywords")}
    codex["skills"] = "./skills/"
    codex["mcpServers"] = "./.mcp.json"
    codex["interface"] = ext["interface"]
    codex["extensions"] = {"com.openai": {k: v for k, v in ext.items() if k != "interface"}}
    mcp = {"mcpServers": m["mcpServers"]}  # el formato Codex omite $schema
    return codex, mcp


def main():
    codex, mcp = build()
    (PLUGIN / ".codex-plugin").mkdir(exist_ok=True)
    (PLUGIN / ".codex-plugin" / "plugin.json").write_text(json.dumps(codex, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (PLUGIN / ".mcp.json").write_text(json.dumps(mcp, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("copia Codex regenerada")


if __name__ == "__main__":
    main()
