import json, os, time
from pathlib import Path
from aliexpress_api import call
import sys
SRC = sys.argv[1] if len(sys.argv) > 1 else "week1_products.json"
prods = json.load(open(SRC))
cands = {p["image"]: Path(p["image"]).stem for p in prods}
tid = os.environ.get("ALIEXPRESS_TRACKING_ID", "").strip() or "default"
ok = 0
for p in prods:
    pid = cands[p["image"]]
    if len(p["link"]) < 120: continue
    for _ in range(4):
        time.sleep(1.5)
        r = call("aliexpress.affiliate.link.generate", promotion_link_type="0", tracking_id=tid,
                 source_values=f"https://www.aliexpress.com/item/{pid}.html")
        if "error_response" not in r: break
    try:
        link = r["aliexpress_affiliate_link_generate_response"]["resp_result"]["result"]["promotion_links"]["promotion_link"][0]["promotion_link"]
        p["link"] = link; ok += 1
    except Exception:
        print("fail", pid, str(r)[:300])
json.dump(prods, open(SRC, "w"), ensure_ascii=False, indent=1)
print("shortened", ok, "of", len(prods), "sample:", prods[0]["link"][:80], len(prods[0]["link"]))
