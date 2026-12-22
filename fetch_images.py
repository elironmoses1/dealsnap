import json, sys
import requests
from pathlib import Path
src = sys.argv[1] if len(sys.argv) > 1 else "weekly_candidates.json"
dst = Path(sys.argv[2] if len(sys.argv) > 2 else "images/week1"); dst.mkdir(parents=True, exist_ok=True)
for x in json.load(open(src)):
    out = dst / f"{x['id']}.jpg"
    if out.exists(): continue
    r = requests.get(x["image"], timeout=30)
    if r.ok: out.write_bytes(r.content); print("ok", x["id"], len(r.content))
    else: print("fail", x["id"], r.status_code)
