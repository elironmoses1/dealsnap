#!/usr/bin/env python3
"""DealSnap IL - מפרסם מוצרים מ-products.json לקבוצת הטלגרם.

שימוש:
  python3 post_to_telegram.py --dry-run     # רק מציג מה היה מתפרסם
  python3 post_to_telegram.py               # מפרסם את כל המוצרים
  python3 post_to_telegram.py --only 1      # מפרסם רק את המוצר ה-2 (מתחילים מ-0)

הגדרות (משתני סביבה, לא בקוד!):
  TELEGRAM_BOT_TOKEN   הטוקן מ-BotFather
  TELEGRAM_CHAT_ID     ברירת מחדל: @DealSnap1IL (מתאים לקבוצה ציבורית)
"""
import argparse
import html
import json
import mimetypes
import os
import sys
import time
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent

FOOTER_LINKS = [
    ("📲 לקבוצת הטלגרם", "https://t.me/DealSnap1IL"),
    ("📘 לדף הפייסבוק", "https://www.facebook.com/profile.php?id=61567481968681"),
    ("📸 לעמוד האינסטגרם", "https://www.instagram.com/dealsnapil/"),
]
# שורת גילוי נאות לטלגרם. ריק = ללא שורה (ההחלטה שלך).
DISCLOSURE = ""


def build_caption(p):
    lines = [f"{p['emoji']}✨ <b>{html.escape(p['title'])}</b> ✨{p['emoji']}", ""]
    lines += [f"✅ {html.escape(b)}" for b in p["bullets"]]
    lines += ["", f'<a href="{html.escape(p["link"], quote=True)}">🛒 להזמנה לחצו כאן</a>', ""]
    lines += [f'{label}: <a href="{url}">לחץ כאן</a>' for label, url in FOOTER_LINKS]
    if DISCLOSURE:
        lines += ["", DISCLOSURE]
    return "\n".join(lines)


def api(token, method, fields, file_field=None, file_path=None):
    url = f"https://api.telegram.org/bot{token}/{method}"
    boundary = uuid.uuid4().hex
    body = b""
    for k, v in fields.items():
        body += (f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n').encode()
    if file_field:
        ctype = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
        body += (f'--{boundary}\r\nContent-Disposition: form-data; name="{file_field}"; '
                 f'filename="{Path(file_path).name}"\r\nContent-Type: {ctype}\r\n\r\n').encode()
        body += Path(file_path).read_bytes() + b"\r\n"
    body += f"--{boundary}--\r\n".encode()
    req = urllib.request.Request(url, data=body, headers={
        "Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", type=int, help="אינדקס מוצר בודד (מתחיל מ-0)")
    ap.add_argument("--delay", type=int, default=5, help="שניות בין פוסטים")
    ap.add_argument("--next", action="store_true", help="מפרסם את המוצר הבא שעוד לא פורסם (לתזמון אוטומטי)")
    args = ap.parse_args()

    products = json.loads((HERE / "products.json").read_text(encoding="utf-8"))
    state_file = HERE / "state.json"
    state = json.loads(state_file.read_text()) if state_file.exists() else {"posted": []}
    next_idx = None
    if args.next:
        pending = [i for i in range(len(products)) if i not in state["posted"]]
        if not pending:
            print("אין מוצרים חדשים בתור. מוסיפים מוצרים ל-products.json.")
            return
        next_idx = pending[0]
        products = [products[next_idx]]
    elif args.only is not None:
        products = [products[args.only]]

    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "@DealSnap1IL")
    if not args.dry_run and not token:
        sys.exit("חסר TELEGRAM_BOT_TOKEN (משתנה סביבה).")

    for i, p in enumerate(products):
        caption = build_caption(p)
        if len(caption) > 1024:
            sys.exit(f"הכיתוב של '{p['title']}' ארוך מדי לתמונה ({len(caption)}/1024).")
        if args.dry_run:
            print(f"--- פוסט {i} | תמונה: {p['image']} ---\n{caption}\n")
            continue
        fields = {"chat_id": chat_id, "caption": caption, "parse_mode": "HTML"}
        img = HERE / p["image"]
        res = api(token, "sendPhoto", fields, "photo", str(img))
        print("נשלח:" if res.get("ok") else "שגיאה:", p["title"], "" if res.get("ok") else res)
        if res.get("ok") and next_idx is not None:
            state["posted"].append(next_idx)
            state_file.write_text(json.dumps(state))
            (HERE / "last_index.txt").write_text(str(next_idx))
        elif not res.get("ok"):
            sys.exit(1)
        time.sleep(args.delay)


if __name__ == "__main__":
    main()
