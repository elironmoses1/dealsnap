"""Collect candidate products per category via the Affiliate API -> candidates_raw.json"""
import json, os, re
from aliexpress_api import call

CATS = {
 "winter": ["electric heater portable", "heated blanket", "thermal gloves touchscreen", "hand warmer rechargeable", "thermal socks winter"],
 "home": ["kitchen organizer", "dehumidifier moisture absorber", "closet organizer", "kitchen gadget", "cleaning brush household"],
 "car": ["car windshield defogger", "car phone holder", "car organizer seat", "car vacuum cleaner portable", "car wiper"],
 "baby": ["baby toy", "baby storage organizer", "baby bath", "kids educational toy"],
 "gadgets": ["mini gadget useful", "led light rechargeable", "portable fan mini", "smart gadget home"],
}
MIN_RATE, MIN_VOL = 90.0, 300
out, seen = [], set()
for cat, kws in CATS.items():
    for kw in kws:
        r = call("aliexpress.affiliate.product.query", keywords=kw, target_currency="ILS",
                 target_language="EN", ship_to_country="IL", page_size=30, sort="LAST_VOLUME_DESC",
                 fields="product_id,product_title,target_sale_price,product_main_image_url,promotion_link,evaluate_rate,lastest_volume,commission_rate,discount,first_level_category_name")
        try:
            prods = r["aliexpress_affiliate_product_query_response"]["resp_result"]["result"]["products"]["product"]
        except Exception:
            print("no results", kw, str(r)[:200]); continue
        for p in prods:
            pid = p["product_id"]
            if pid in seen: continue
            try:
                rate = float(str(p.get("evaluate_rate", "0")).strip("%"))
                comm = float(str(p.get("commission_rate", "0")).strip("%"))
                price = float(p["target_sale_price"])
            except Exception:
                continue
            vol = int(p.get("lastest_volume") or 0)
            if rate < MIN_RATE or vol < MIN_VOL or price > 250 or price < 5: continue
            seen.add(pid)
            out.append({"cat": cat, "kw": kw, "id": pid, "title": p["product_title"], "price": price,
                        "rate": rate, "vol": vol, "comm": comm, "discount": p.get("discount"),
                        "image": p["product_main_image_url"], "link": p["promotion_link"]})
json.dump(out, open("candidates_raw.json", "w"), ensure_ascii=False, indent=1)
print("candidates:", len(out))
