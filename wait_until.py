#!/usr/bin/env python3
"""ממתין עד שעת הפרסום המדויקת. ה-workflow מופעל מוקדם (GitHub מאחר הרצות מתוזמנות),
והסקריפט ישן עד שעת היעד (UTC). הרצה ידנית (בלי SCHEDULE) לא ממתינה."""
import datetime as dt, os, sys, time

# cron (הפעלה מוקדמת) -> שעת פרסום ביעד, UTC
TARGETS = {
    "7 8 * * 0-4": "10:00",    # 12:00 שעון ישראל (חורף)
    "37 10 * * 0-4": "12:30",  # 14:30
    "7 13 * * 0-4": "15:00",   # 17:00
    "37 15 * * 0-4": "17:30",  # 19:30
    "7 17 * * 0-4": "19:00",   # 21:00
}
s = os.environ.get("SCHEDULE", "").strip()
if s not in TARGETS:
    print("הרצה ידנית או cron לא מוכר - בלי המתנה.")
    sys.exit(0)
h, m = map(int, TARGETS[s].split(":"))
now = dt.datetime.now(dt.timezone.utc)
target = now.replace(hour=h, minute=m, second=0, microsecond=0)
wait = (target - now).total_seconds()
if wait <= 0:
    print(f"כבר עבר זמן היעד ({TARGETS[s]} UTC) - מפרסם עכשיו.")
    sys.exit(0)
wait = min(wait, 3 * 3600)
print(f"ממתין {int(wait // 60)} דקות עד {TARGETS[s]} UTC")
time.sleep(wait)
