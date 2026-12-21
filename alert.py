#!/usr/bin/env python3
"""שולח התראה פרטית בטלגרם לאלירון כשהפרסום נכשל או כשהתור כמעט נגמר.
דורש: TELEGRAM_BOT_TOKEN ו-ALERT_CHAT_ID (סודות ב-GitHub). בלי ALERT_CHAT_ID - מדלג."""
import json, os, sys, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
token = os.environ.get("TELEGRAM_BOT_TOKEN")
chat = os.environ.get("ALERT_CHAT_ID")
if not token or not chat:
    print("אין ALERT_CHAT_ID - מדלג על התראה.")
    sys.exit(0)


def send(text):
    data = urllib.parse.urlencode({"chat_id": chat, "text": text, "disable_web_page_preview": "true"}).encode()
    try:
        urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage", data=data), timeout=30)
        print("התראה נשלחה.")
    except Exception as e:
        print("שליחת ההתראה נכשלה:", e)


if "--test" in sys.argv:
    send("✅ DealSnap: בדיקת התראות עובדת. תקבל כאן הודעה רק אם משהו נכשל או שהתור כמעט נגמר.")
elif "--queue" in sys.argv:
    products = json.loads((HERE / "products.json").read_text(encoding="utf-8"))
    posted = json.loads((HERE / "state.json").read_text())["posted"]
    left = len(products) - len(posted)
    if left <= 2:
        send(f"📦 DealSnap: נשארו {left} מוצרים בתור. בקש ממני להכין את רשימת השבוע הבא לאישור.")
else:
    problems = []
    if os.environ.get("JOB_STATUS") == "failure":
        problems.append("הפרסום בטלגרם")
    if os.environ.get("IG_OUT") == "failure":
        problems.append("הפרסום באינסטגרם")
    if os.environ.get("FB_OUT") == "failure":
        problems.append("הפרסום בפייסבוק")
    if os.environ.get("REEL_OUT") == "failure":
        problems.append("הריל היומי")
    if problems:
        send("⚠️ DealSnap: נכשל " + ", ".join(problems) + ".\nפרטים: " + os.environ.get("RUN_URL", ""))
