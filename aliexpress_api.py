"""AliExpress Affiliate API client (sync gateway, sha256 signing)."""
import hashlib, hmac, os, sys, time, json
import requests

GATEWAY = "https://api-sg.aliexpress.com/sync"


def call(method, **params):
    key = os.environ["ALIEXPRESS_APP_KEY"].strip()
    secret = os.environ["ALIEXPRESS_APP_SECRET"].strip()
    p = {
        "app_key": key,
        "timestamp": str(int(time.time() * 1000)),
        "sign_method": "sha256",
        "method": method,
    }
    p.update({k: str(v) for k, v in params.items() if v is not None})
    base = "".join(k + p[k] for k in sorted(p))
    p["sign"] = hmac.new(secret.encode(), base.encode(), hashlib.sha256).hexdigest().upper()
    r = requests.post(GATEWAY, data=p, timeout=30)
    try:
        return r.json()
    except Exception:
        return {"http": r.status_code, "text": r.text[:500]}


def search(keywords, page_size=5):
    return call(
        "aliexpress.affiliate.product.query",
        keywords=keywords,
        target_currency="ILS",
        target_language="EN",
        ship_to_country="IL",
        tracking_id=os.environ.get("ALIEXPRESS_TRACKING_ID") or None,
        page_size=page_size,
        sort="LAST_VOLUME_DESC",
        fields="product_id,product_title,target_sale_price,product_main_image_url,promotion_link,evaluate_rate,lastest_volume",
    )


if __name__ == "__main__":
    kw = sys.argv[1] if len(sys.argv) > 1 else "baby bottle drying rack"
    res = search(kw)
    print(json.dumps(res, ensure_ascii=False, indent=2)[:4000])
    k = os.environ["ALIEXPRESS_APP_KEY"]; sc = os.environ["ALIEXPRESS_APP_SECRET"]
    print("key len", len(k), len(k.strip()), "secret len", len(sc), len(sc.strip()))
