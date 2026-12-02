#!/usr/bin/env python3
"""מפרסם בדף הפייסבוק את המוצר שפורסם עכשיו בטלגרם (last_index.txt).
דורש: FACEBOOK_PAGE_TOKEN (סוד ב-GitHub). בלי טוקן - מדלג בשקט."""
import argparse, json, os, sys, urllib.parse, urllib.request, urllib.error
from pathlib import Path

HERE = Path(__file__).parent
REPO_RAW = "https://raw.githubusercontent.com/elironmoses1/dealsnap/main/"
GRAPH = "https://graph.facebook.com/v21.0"
PAGE_ID = "443023252231109"
DISCLOSURE = "פוסט שיווקי – הקישור הוא קישור שותפים 🙏"


def build_caption(p):
    lines = [f"{p['emoji']}✨ {p['title']} ✨{p['emoji']}", ""]
    lines += [f"✅ {b}" for b in p["bullets"]]
    lines += ["", f"🛒 להזמנה: {p['link']}", "",
              "📲 עוד דילים בטלגרם: https://t.me/DealSnap1IL",
              "📸 אינסטגרם: https://www.instagram.com/dealsnapil/", "", DISCLOSURE]
    return "\n".join(lines)


def call(path, params, method="POST"):
    data = urllib.parse.urlencode(params)
    url = f"{GRAPH}/{path}"
    req = urllib.request.Request(url, data=data.encode(), method="POST") if method == "POST" \
        else urllib.request.Request(f"{url}?{data}", method="GET")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"error": json.loads(e.read().decode() or "{}")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", type=int)
    args = ap.parse_args()

    products = json.loads((HERE / "products.json").read_text(encoding="utf-8"))
    if args.only is not None:
        idx = args.only
    else:
        f = HERE / "last_index.txt"
        if not f.exists():
            print("אין מוצר חדש לפייסבוק.")
            return
        idx = int(f.read_text().strip())
    p = products[idx]
    caption = build_caption(p)
    url = REPO_RAW + p["image"]
    if args.dry_run:
        print(f"--- פייסבוק | {url} ---\n{caption}")
        return

    token = os.environ.get("FACEBOOK_PAGE_TOKEN")
    if not token:
        print("חסר FACEBOOK_PAGE_TOKEN - מדלג על פייסבוק.")
        return
    # טוקן משתמש-מערכת: מבקשים ממנו טוקן של הדף עצמו
    pg = call(PAGE_ID, {"fields": "access_token", "access_token": token}, method="GET")
    if "access_token" not in pg:
        print("לא התקבל טוקן דף. תשובה:", json.dumps({k: v for k, v in pg.items() if k != "access_token"}, ensure_ascii=False))
        acc = call("me/accounts", {"access_token": token}, method="GET")
        print("me/accounts:", json.dumps({"keys": list(acc.keys()), "pages": [(d.get("id"), d.get("name")) for d in acc.get("data", [])], "error": acc.get("error")}, ensure_ascii=False))
        for d in acc.get("data", []):
            if d.get("id") == PAGE_ID and d.get("access_token"):
                pg = {"access_token": d["access_token"]}
    page_token = pg.get("access_token", token)
    res = call(f"{PAGE_ID}/photos", {"url": url, "caption": caption, "access_token": page_token})
    if "id" not in res and "post_id" not in res:
        sys.exit(f"שגיאה בפרסום בפייסבוק: {res}")
    print("פורסם בפייסבוק:", p["title"])


if __name__ == "__main__":
    main()
