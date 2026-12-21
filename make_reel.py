#!/usr/bin/env python3
"""Reel generator v2 (1080x1920, silent mp4) from products.json.
usage: python3 make_reel.py INDEX [out.mp4] [--cta "text"]"""
import json, math, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H, DUR = 1080, 1920, 12
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
YEL, RED, WHITE, BLACK = (255, 214, 0), (230, 30, 50), (255, 255, 255), (15, 15, 15)
PILLS = [(255, 70, 90), (255, 140, 0), (120, 70, 230)]


def font(n): return ImageFont.truetype(FB, n)


def tl(d, t, f): return d.textlength(t, font=f, direction="rtl", language="he")


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if tl(d, t, f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + ([cur] if cur else [])


def canvas(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def hook():
    im = canvas(); d = ImageDraw.Draw(im); cx, cy, R1, R2 = 150, 160, 110, 82
    pts = [(cx + (R1 if i % 2 == 0 else R2) * math.cos(math.pi * i / 12 - math.pi / 2),
            cy + (R1 if i % 2 == 0 else R2) * math.sin(math.pi * i / 12 - math.pi / 2)) for i in range(24)]
    d.polygon(pts, fill=RED, outline=WHITE, width=8)
    d.text((cx, cy - 20), "דיל", font=font(50), fill=YEL, anchor="mm", stroke_width=5, stroke_fill=BLACK, direction="rtl", language="he")
    d.text((cx, cy + 26), "חם!", font=font(50), fill=WHITE, anchor="mm", stroke_width=5, stroke_fill=BLACK, direction="rtl", language="he")
    return im


def title(text):
    im = canvas(); d = ImageDraw.Draw(im); f = font(92)
    lines = wrap(d, text, f, 960); y0 = 345
    for i, l in enumerate(lines):
        d.text((W // 2, y0 + i * 118), l, font=f, fill=YEL, anchor="mm", stroke_width=10, stroke_fill=BLACK, direction="rtl", language="he")
    return im


def pill(text, color, y):
    im = canvas(); d = ImageDraw.Draw(im); f = font(54); h = 112
    d.rounded_rectangle((50, y + 8, W - 50, y + h + 8), 56, fill=BLACK)
    d.rounded_rectangle((50, y, W - 50, y + h), 56, fill=color, outline=WHITE, width=6)
    cx, cy = W - 120, y + h // 2
    d.ellipse((cx - 36, cy - 36, cx + 36, cy + 36), fill=WHITE)
    d.line((cx - 17, cy + 2, cx - 4, cy + 16, cx + 19, cy - 14), fill=color, width=11, joint="curve")
    d.text((W // 2 - 40, cy), text, font=f, fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=BLACK, direction="rtl", language="he")
    return im


def cta(text, y):
    im = canvas(); d = ImageDraw.Draw(im); f = font(60); h = 130
    d.rounded_rectangle((50, y + 10, W - 50, y + h + 10), 70, fill=BLACK)
    d.rounded_rectangle((50, y, W - 50, y + h), 70, fill=YEL, outline=WHITE, width=6)
    d.text((W // 2, y + h // 2), text, font=f, fill=BLACK, anchor="mm", direction="rtl", language="he")
    return im


def main():
    a = sys.argv[1:]
    cta_text = "הקישור בכיתוב 👇".replace(" 👇", "")
    if "--cta" in a:
        i = a.index("--cta"); cta_text = a[i + 1]; del a[i:i + 2]
    idx = int(a[0]); out = Path(a[1] if len(a) > 1 else f"reel_{idx}.mp4")
    p = json.loads((HERE / "products.json").read_text(encoding="utf-8"))[idx]
    tmp = Path(tempfile.mkdtemp())
    layers = [("hook", hook(), 0.2, "y"), ("title", title(p["title"]), 0.8, "x")]
    for i, b in enumerate(p["bullets"][:3]):
        layers.append((f"b{i}", pill(b, PILLS[i], 1235 + i * 125), 2.5 + 1.5 * i, "x"))
    layers.append(("cta", cta(cta_text, 1610), 7.5, "x"))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", str(DUR), "-framerate", "25", "-i", str(HERE / p["image"])]
    for n, im, t, k in layers:
        im.save(tmp / f"{n}.png"); cmd += ["-loop", "1", "-t", str(DUR), "-framerate", "25", "-i", str(tmp / f"{n}.png")]
    fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=45:5,eq=brightness=-0.25:saturation=1.4[bg];"
          f"[0:v]scale=660:660:force_original_aspect_ratio=decrease,zoompan=z='min(zoom+0.0006,1.10)':d={DUR*25}:s=660x660:fps=25[fg];"
          f"[bg][fg]overlay=(W-w)/2:545[v0]")
    prev = "v0"
    for i, (n, im, t, k) in enumerate(layers):
        if k == "x":
            pos = f"x='if(lt(t,{t}),{W},max(0,{W}-(t-{t})*6000))':y=0"
        else:
            pos = f"x=0:y='if(lt(t,{t}),-400,min(0,-400+(t-{t})*3000))'"
        fc += f";[{i+1}:v]format=rgba[l{i}];[{prev}][l{i}]overlay={pos}:eof_action=pass[o{i}]"
        prev = f"o{i}"
    fc += f";[{prev}]format=yuv420p[vout]"
    cmd += ["-filter_complex", fc, "-map", "[vout]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-r", "25", "-t", str(DUR), str(out)]
    subprocess.run(cmd, check=True); print("ok", out, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
