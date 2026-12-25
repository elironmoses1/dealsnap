"""Week-3 candidates -> candidates_raw_w2.json (skips products already used)."""
import json, time
from aliexpress_api import call

CATS = {
 "winter": ["heated gloves winter", "warm slippers indoor", "hand warmer rechargeable", "thermal socks", "beanie hat winter"],
 "home": ["door draft stopper", "cable organizer", "wall hooks adhesive", "vacuum storage bags", "night light motion sensor"],
 "kitchen": ["knife sharpener", "fridge organizer", "garlic press", "portable blender", "dish drying rack"],
 "car": ["car phone holder", "car vacuum cleaner portable", "car sun shade", "windshield snow cover"],
 "kids": ["kids water bottle", "baby bath toy", "kids drawing board", "toddler snack cup"],
 "gadgets": ["power bank", "usb charger fast", "bluetooth speaker mini", "ring light phone"],
 "pets": ["pet water fountain", "cat litter mat", "dog toy chew"],
 "health": ["massage gun", "posture corrector", "neck massager"],
}
used = {str(x["id"]) for f in ("candidates_raw.json","candidates_raw_w2.json") for x in json.load(open(f))}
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
json.dump(out, open("candidates_raw_w3.json", "w"), ensure_ascii=False, indent=1)
print("candidates:", len(out))
