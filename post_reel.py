#!/usr/bin/env python3
"""Make a reel for a product and publish it to Instagram (Reels) and the Facebook page.
usage: python3 post_reel.py [--only N] [--no-ig] [--no-fb] [--make-only]
Without --only uses last_index.txt. The mp4 is written to reels/<id>.mp4 and must be
pushed to the repo (public raw URL) before publishing - the workflow does that."""
import argparse, json, os, subprocess, sys, time
from pathlib import Path
import post_to_instagram as ig
import post_to_facebook as fb

HERE = Path(__file__).parent


def reel_path(p):
    return HERE / "reels" / (Path(p["image"]).stem + ".mp4")


def make(idx, p):
    out = reel_path(p); out.parent.mkdir(exist_ok=True)
    if not out.exists():
        subprocess.run([sys.executable, str(HERE / "make_reel.py"), str(idx), str(out)], check=True)
    return out


def post_ig(p, url):
    token, uid = os.environ.get("INSTAGRAM_ACCESS_TOKEN"), os.environ.get("IG_USER_ID")
    if not token or not uid: print("חסר טוקן אינסטגרם - מדלג"); return True
    res = ig.call(f"{uid}/media", {"media_type": "REELS", "video_url": url, "caption": ig.build_caption(p),
                                    "share_to_feed": "true", "access_token": token})
    if "id" not in res: print("שגיאה ביצירת ריל באינסטגרם:", res); return False
    cid = res["id"]
    for _ in range(40):
        st = ig.call(cid, {"fields": "status_code,status", "access_token": token}, method="GET")
        if st.get("status_code") == "FINISHED": break
        if st.get("status_code") == "ERROR": print("עיבוד הריל נכשל:", st); return False
        time.sleep(8)
    pub = ig.call(f"{uid}/media_publish", {"creation_id": cid, "access_token": token})
    if "id" not in pub: print("שגיאה בפרסום ריל באינסטגרם:", pub); return False
    print("ריל פורסם באינסטגרם:", p["title"]); return True


def post_fb(p, url):
    token = os.environ.get("FACEBOOK_PAGE_TOKEN")
    if not token: print("חסר טוקן פייסבוק - מדלג"); return True
    pg = fb.call(fb.PAGE_ID, {"fields": "access_token", "access_token": token}, method="GET")
    page_token = pg.get("access_token", token)
    res = fb.call(f"{fb.PAGE_ID}/videos", {"file_url": url, "description": fb.build_caption(p),
                                            "access_token": page_token})
    if "id" not in res: print("שגיאה בפרסום ריל בפייסבוק:", res); return False
    print("ריל פורסם בפייסבוק:", p["title"]); return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", type=int); ap.add_argument("--no-ig", action="store_true")
    ap.add_argument("--no-fb", action="store_true"); ap.add_argument("--make-only", action="store_true")
    a = ap.parse_args()
    products = json.loads((HERE / "products.json").read_text(encoding="utf-8"))
    if a.only is not None: idx = a.only
    else:
        f = HERE / "last_index.txt"
        if not f.exists(): print("אין מוצר לריל."); return
        idx = int(f.read_text().strip())
    p = products[idx]; mp4 = make(idx, p)
    if a.make_only: print("נוצר", mp4); return
    url = ig.REPO_RAW + "reels/" + mp4.name
    ok = True
    if not a.no_ig: ok &= post_ig(p, url)
    if not a.no_fb: ok &= post_fb(p, url)
    if not ok: sys.exit(1)


if __name__ == "__main__":
    main()
