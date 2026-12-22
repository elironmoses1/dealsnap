"""Week-2 candidates -> candidates_raw_w2.json (skips products already used)."""
import json, time
from aliexpress_api import call

CATS = {
 "winter": ["thermal underwear set", "electric scarf heated", "umbrella windproof compact", "waterproof shoe cover rain", "electric blanket throw"],
 "home": ["bathroom organizer shelf", "shoe rack organizer", "storage box foldable", "lint remover", "led strip lights room"],
 "kitchen": ["silicone kitchen utensils", "vegetable chopper manual", "food storage containers", "oil spray bottle kitchen", "egg cooker steamer"],
 "car": ["car seat cover cushion", "car air freshener vent", "car trash can", "tire inflator portable"],
 "kids": ["kids toy educational montessori", "baby feeding silicone", "kids lunch box", "baby safety corner protector"],
 "gadgets": ["mini projector portable", "wireless earbuds bluetooth", "phone stand desk", "smart watch band"],
 "pets": ["cat toy interactive", "dog leash retractable", "pet hair remover"],
}
used = {str(x["id"]) for x in json.load(open("candidates_raw.json"))}
out, seen = [], set(used)
for cat, kws in CATS.items():
    for kw in kws:
        time.sleep(1.2)
        r = call("aliexpress.affiliate.product.query", keywords=kw, target_currency="ILS", target_language="EN",
                 ship_to_country="IL", page_size=30, sort="LAST_VOLUME_DESC",
                 fields="product_id,product_title,target_sale_price,product_main_image_url,promotion_link,evaluate_rate,lastest_volume,commission_rate,discount")
        try:
            prods = r["aliexpress_affiliate_product_query_response"]["resp_result"]["result"]["products"]["product"]
        except Exception:
            print("no results", kw, str(r)[:200]); continue
        for p in prods:
            pid = str(p["product_id"])
            if pid in seen: continue
            try:
                rate = float(str(p.get("evaluate_rate", "0")).strip("%")); comm = float(str(p.get("commission_rate", "0")).strip("%"))
                price = float(p["target_sale_price"])
            except Exception: continue
            vol = int(p.get("lastest_volume") or 0)
            if rate < 92 or vol < 500 or price > 200 or price < 5: continue
            seen.add(pid)
            out.append({"cat": cat, "kw": kw, "id": int(pid), "title": p["product_title"], "price": price, "rate": rate,
                        "vol": vol, "comm": comm, "image": p["product_main_image_url"], "link": p["promotion_link"]})
json.dump(out, open("candidates_raw_w2.json", "w"), ensure_ascii=False, indent=1)
print("candidates:", len(out))
