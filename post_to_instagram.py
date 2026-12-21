#!/usr/bin/env python3
"""מפרסם באינסטגרם את המוצר שפורסם עכשיו בטלגרם (last_index.txt).
דורש: INSTAGRAM_ACCESS_TOKEN (סוד ב-GitHub), IG_USER_ID. בלי טוקן - מדלג בשקט."""
import argparse, json, os, sys, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path

HERE = Path(__file__).parent
REPO_RAW = "https://raw.githubusercontent.com/elironmoses1/dealsnap/main/"
GRAPH = "https://graph.facebook.com/v21.0"
DISCLOSURE = "פוסט שיווקי – הקישור הוא קישור שותפים 🙏"
HASHTAGS = "#DealSnapIL #דילים #מציאות #קניות"


def build_caption(p):
    lines = [f"{p['emoji']}✨ {p['title']} ✨{p['emoji']}", ""]
    lines += [f"✅ {b}" for b in p["bullets"]]
    lines += ["", f"🛒 להזמנה (להעתיק לדפדפן):\n{p['link']}", "",
              "📲 טלגרם: t.me/DealSnap1IL",
              "📘 פייסבוק: facebook.com/profile.php?id=61567481968681", "", DISCLOSURE, HASHTAGS]
    return "\n".join(lines)


def jpg_for(p):
    src = HERE / p["image"]
    dst = HERE / "images" / "ig" / (src.stem + ".jpg")
    if not dst.exists():
        from PIL import Image
        im = Image.open(src)
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            bg = Image.new("RGB", im.size, (255, 255, 255))
            bg.paste(im, mask=im.split()[-1])
            im = bg
        else:
            im = im.convert("RGB")
        dst.parent.mkdir(exist_ok=True)
        im.save(dst, "JPEG", quality=92)
    return dst


def call(path, params, method="POST"):
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(f"{GRAPH}/{path}" if method == "POST" else f"{GRAPH}/{path}?{data.decode()}",
                                 data=data if method == "POST" else None, method=method)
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
            print("אין מוצר חדש לאינסטגרם.")
            return
        idx = int(f.read_text().strip())
    p = products[idx]
    caption = build_caption(p)
    jpg = jpg_for(p)
    url = REPO_RAW + "images/ig/" + jpg.name
    if args.dry_run:
        print(f"--- אינסטגרם | {url} ---\n{caption}")
        return

    token = os.environ.get("INSTAGRAM_ACCESS_TOKEN")
    ig_id = os.environ.get("IG_USER_ID")
    if not token or not ig_id:
        print("חסר INSTAGRAM_ACCESS_TOKEN או IG_USER_ID - מדלג על אינסטגרם.")
        return

    # הקבצים צריכים להיות זמינים בכתובת הציבורית; ה-workflow דוחף אותם לפני השלב הזה
    res = call(f"{ig_id}/media", {"image_url": url, "caption": caption, "access_token": token})
    if "id" not in res:
        sys.exit(f"שגיאה ביצירת מדיה: {res}")
    cid = res["id"]
    for _ in range(12):
        st = call(cid, {"fields": "status_code", "access_token": token}, method="GET")
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            sys.exit(f"עיבוד התמונה נכשל: {st}")
        time.sleep(5)
    pub = call(f"{ig_id}/media_publish", {"creation_id": cid, "access_token": token})
    if "id" not in pub:
        sys.exit(f"שגיאה בפרסום: {pub}")
    print("פורסם באינסטגרם:", p["title"])


if __name__ == "__main__":
    main()
