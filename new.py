"""Cria um post novo já com o cabeçalho preenchido.

Uso:  python new.py blog "Título do texto"
      python new.py gamedev "Devlog #2"
"""

import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

if len(sys.argv) != 3 or sys.argv[1] not in ("blog", "gamedev"):
    sys.exit(__doc__)

section, title = sys.argv[1], sys.argv[2]
slug = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
slug = re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")

path = Path(__file__).parent / "content" / section / f"{slug}.md"
if path.exists():
    sys.exit(f"já existe: {path}")

path.write_text(f"---\ntitle: {title}\ndate: {date.today()}\ndraft: true\n---\n\n", encoding="utf-8")
print(f"criado: {path}\n(tire a linha 'draft: true' quando quiser publicar)")
