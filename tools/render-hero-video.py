"""Render a seamlessly looping dark-red "network constellation" background.

Original artwork generated procedurally for keith-tachibana.com (see assets/videos/README.md), so there is
no third-party license to track. Usage:
    python3 render_plexus.py OUT_DIR [--w 1280 --h 720 --fps 24 --secs 12 --seed 7]
Writes frame_0000.png ... into OUT_DIR.
"""
import argparse, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--w", type=int, default=1280)
ap.add_argument("--h", type=int, default=720)
ap.add_argument("--fps", type=int, default=24)
ap.add_argument("--secs", type=int, default=12)
ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

W, H, SS = a.w, a.h, 2               # supersample 2x for smooth lines
F = a.fps * a.secs
rng = np.random.default_rng(a.seed)

# Three depth layers: far (slow, dim, small), mid, near (faster, brighter).
layers = [
    dict(n=46, amp=(18, 34), speed=(1, 1), bright=0.45, r=1.4, link=0.13),
    dict(n=34, amp=(30, 60), speed=(1, 2), bright=0.75, r=2.0, link=0.16),
    dict(n=18, amp=(50, 90), speed=(1, 2), bright=1.00, r=2.8, link=0.19),
]
nodes = []
for li, L in enumerate(layers):
    for _ in range(L["n"]):
        nodes.append(dict(
            layer=li,
            bx=rng.uniform(-0.05, 1.05) * W, by=rng.uniform(-0.05, 1.05) * H,
            ax=rng.uniform(*L["amp"]) * W / 1280, ay=rng.uniform(*L["amp"]) * H / 720,
            kx=int(rng.integers(L["speed"][0], L["speed"][1] + 1)),
            ky=int(rng.integers(L["speed"][0], L["speed"][1] + 1)),
            px=rng.uniform(0, 2 * math.pi), py=rng.uniform(0, 2 * math.pi),
            tw=rng.uniform(0, 2 * math.pi),
        ))

# Static background: near-black with a soft red bloom echoing the old hero image.
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt(((xx - W * 0.5) / (W * 0.55)) ** 2 + ((yy - H * 0.55) / (H * 0.6)) ** 2)
bloom = np.clip(1 - d, 0, 1) ** 2
bg = np.zeros((H, W, 3), np.float32)
bg[..., 0] = 10 + 40 * bloom
bg[..., 1] = 9 + 4 * bloom
bg[..., 2] = 10 + 3 * bloom

LINE = np.array([224, 45, 0], np.float32)     # site accent #e02d00
NODE = np.array([255, 120, 80], np.float32)
GLOW = np.array([200, 20, 0], np.float32)

for f in range(F):
    t = f / F  # 0..1, loop closes exactly because frequencies are integers
    pos = []
    for n in nodes:
        x = n["bx"] + n["ax"] * math.sin(2 * math.pi * n["kx"] * t + n["px"])
        y = n["by"] + n["ay"] * math.cos(2 * math.pi * n["ky"] * t + n["py"])
        pos.append((x, y))
    pos = np.array(pos)

    lines = Image.new("L", (W * SS, H * SS), 0)
    dots = Image.new("L", (W * SS, H * SS), 0)
    dl, dd = ImageDraw.Draw(lines), ImageDraw.Draw(dots)

    # links only within the same or adjacent layer, faded by distance
    for i in range(len(nodes)):
        li = nodes[i]["layer"]
        maxd = layers[li]["link"] * W
        for j in range(i + 1, len(nodes)):
            lj = nodes[j]["layer"]
            if abs(li - lj) > 1:
                continue
            dx, dy = pos[i] - pos[j]
            dist = math.hypot(dx, dy)
            lim = min(maxd, layers[lj]["link"] * W)
            if dist < lim:
                b = (1 - dist / lim) ** 1.5 * min(layers[li]["bright"], layers[lj]["bright"])
                dl.line([tuple(pos[i] * SS), tuple(pos[j] * SS)],
                        fill=int(185 * b), width=SS if li + lj < 3 else 2 * SS)

    for n, (x, y) in zip(nodes, pos):
        L = layers[n["layer"]]
        tw = 0.75 + 0.25 * math.sin(2 * math.pi * 2 * t + n["tw"])  # gentle twinkle, loops
        r = L["r"] * SS
        dd.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r],
                   fill=int(255 * L["bright"] * tw))

    lines = lines.resize((W, H), Image.LANCZOS)
    dots = dots.resize((W, H), Image.LANCZOS)
    glow = Image.fromarray(np.maximum(np.asarray(lines), np.asarray(dots)))
    glow = glow.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BILINEAR)

    ln = np.asarray(lines, np.float32)[..., None] / 255
    dt = np.asarray(dots, np.float32)[..., None] / 255
    gl = np.asarray(glow, np.float32)[..., None] / 255
    img = bg + ln * LINE + dt * NODE + gl * GLOW * 0.9
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(
        os.path.join(a.out, f"frame_{f:04d}.png"), compress_level=1)
    if f % 48 == 0:
        print("frame", f, "/", F, flush=True)
