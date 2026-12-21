#!/usr/bin/env python3
"""Make a 1080x1920 reel (mp4, silent) from a product dict in products.json.
usage: python3 make_reel.py INDEX [out.mp4]"""
import json, subprocess, sys, tempfile, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H, DUR = 1080, 1920, 12
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
RED, YEL, WHITE = (220, 40, 40), (255, 196, 0), (255, 255, 255)


def font(n): return ImageFont.truetype(FONT, n)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f, direction="rtl", language="he") <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def text_layer(lines_text, f, fill, box_fill, y, pad=28, maxw=940):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lines = []
    for t in lines_text: lines += wrap(d, t, f, maxw)
    lh = int(f.size * 1.35); h = lh * len(lines) + pad * 2
    d.rounded_rectangle((W // 2 - maxw // 2 - pad, y, W // 2 + maxw // 2 + pad, y + h), 28, fill=box_fill)
    for i, l in enumerate(lines):
        d.text((W // 2, y + pad + i * lh + lh // 2), l, font=f, fill=fill, anchor="mm", direction="rtl", language="he")
    return im, h


def main():
    idx = int(sys.argv[1]); out = Path(sys.argv[2] if len(sys.argv) > 2 else f"reel_{idx}.mp4")
    p = json.loads((HERE / "products.json").read_text(encoding="utf-8"))[idx]
    tmp = Path(tempfile.mkdtemp())
    title, _ = text_layer([f"{p['emoji']} {p['title']}" if False else p["title"]], font(64), WHITE, RED + (235,), 130)
    title.save(tmp / "title.png")
    for i, b in enumerate(p["bullets"][:3]):
        im, _ = text_layer(["✓ " + b if False else b], font(50), (30, 30, 30), (255, 255, 255, 240), 1270 + i * 135)
        im.save(tmp / f"b{i}.png")
    cta, _ = text_layer(["הקישור בביו ובתגובות 👇" if False else "הקישור בביו ובתגובות"], font(56), (30, 30, 30), YEL + (255,), 1700)
    cta.save(tmp / "cta.png")
    img = HERE / p["image"]
    fc = (
        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:5,eq=brightness=-0.12[bg];"
        f"[0:v]scale=940:940:force_original_aspect_ratio=decrease,zoompan=z='min(zoom+0.0006,1.12)':d={DUR*25}:s=940x940:fps=25[fg];"
        f"[bg][fg]overlay=(W-w)/2:300[v0];"
        f"[v0][1:v]overlay=0:0[v1];"
        f"[2:v]format=rgba,fade=t=in:st=2:d=0.5:alpha=1[b0];[3:v]format=rgba,fade=t=in:st=4:d=0.5:alpha=1[b1];"
        f"[4:v]format=rgba,fade=t=in:st=6:d=0.5:alpha=1[b2];[5:v]format=rgba,fade=t=in:st=8.5:d=0.5:alpha=1[c];"
        f"[v1][b0]overlay=0:0[v2];[v2][b1]overlay=0:0[v3];[v3][b2]overlay=0:0[v4];[v4][c]overlay=0:0,format=yuv420p[vout]"
    )
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", str(DUR), "-framerate", "25", "-i", str(img)]
    for n in ["title.png", "b0.png", "b1.png", "b2.png", "cta.png"]:
        cmd += ["-loop", "1", "-t", str(DUR), "-framerate", "25", "-i", str(tmp / n)]
    cmd += ["-filter_complex", fc, "-map", "[vout]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-r", "25", "-t", str(DUR), str(out)]
    subprocess.run(cmd, check=True)
    print("ok", out, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
