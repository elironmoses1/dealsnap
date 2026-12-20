import json, os, requests
from pathlib import Path
d = Path("images/week1"); d.mkdir(parents=True, exist_ok=True)
for x in json.load(open("weekly_candidates.json")):
    out = d / f"{x['id']}.jpg"
    if out.exists(): continue
    r = requests.get(x["image"], timeout=30)
    if r.ok: out.write_bytes(r.content); print("ok", x["id"], len(r.content))
    else: print("fail", x["id"], r.status_code)
