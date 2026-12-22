#!/usr/bin/env python3
"""בוחר מוצר חדש (שעוד לא פורסם) לריל היומי, מסמן אותו כפורסם ושומר ב-last_index.txt."""
import json
from pathlib import Path
HERE = Path(__file__).parent
products = json.loads((HERE / "products.json").read_text())
sf = HERE / "state.json"
state = json.loads(sf.read_text())
pending = [i for i in range(len(products)) if i not in state["posted"]]
if not pending:
    raise SystemExit("אין מוצרים בתור לריל")
idx = pending[0]
state["posted"].append(idx)
sf.write_text(json.dumps(state))
(HERE / "last_index.txt").write_text(str(idx))
print("reel product", idx, products[idx]["title"])
