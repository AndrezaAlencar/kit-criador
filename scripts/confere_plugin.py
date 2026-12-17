"""Confere o plugin antes de publicar: manifestos válidos, frontmatter das skills e links relativos existentes.

Uso: python scripts/confere_plugin.py   (sai com 1 se houver problema)
"""
import json
import re
import sys
import tomllib
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
problemas = []

for nome in ("plugin.json", "marketplace.json"):
    try:
        json.loads((RAIZ / ".claude-plugin" / nome).read_text(encoding="utf-8"))
    except Exception as e:
        problemas.append(f".claude-plugin/{nome}: {e}")

for skill in sorted((RAIZ / "skills").glob("*/SKILL.md")):
    txt = skill.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", txt, re.S)
    if not m:
        problemas.append(f"{skill.relative_to(RAIZ)}: sem frontmatter")
        continue
    campos = dict(re.findall(r"^(\w+):\s*(.+)$", m.group(1), re.M))
    if campos.get("name") != skill.parent.name:
        problemas.append(f"{skill.relative_to(RAIZ)}: name '{campos.get('name')}' difere da pasta")
    desc = campos.get("description", "")
    if not desc or len(desc) > 1024:
        problemas.append(f"{skill.relative_to(RAIZ)}: description vazia ou com mais de 1024 caracteres ({len(desc)})")
    for ref in set(re.findall(r"`((?:\.\./)*[\w./-]+\.(?:md|toml|html|json))`", txt)):
        if "<" in ref or ref.startswith(("final/", "edit/", "publicacao/", "plano/", "qc/")):
            continue
        if "/" in ref and not (skill.parent / ref).resolve().exists():
            problemas.append(f"{skill.relative_to(RAIZ)}: link quebrado {ref}")

for receita in sorted((RAIZ / "kit_criador" / "receitas").glob("*.toml")):
    try:
        r = tomllib.loads(receita.read_text(encoding="utf-8"))
        assert r.get("id") == receita.stem, f"id '{r.get('id')}' difere do arquivo"
        for sec in ("formato", "audio", "etapas"):
            assert sec in r, f"falta [{sec}]"
    except Exception as e:
        problemas.append(f"{receita.relative_to(RAIZ)}: {e}")

if problemas:
    print("\n".join(problemas))
    sys.exit(1)
print("plugin ok")
