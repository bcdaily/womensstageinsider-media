#!/usr/bin/env python3
"""Stamp a WomensStageInsider logo watermark onto an image (square, 4:5, or 9:16).

Usage (concept 3 'Trophy in the Beam' is the chosen brand mark and the default):
  /workspace/.venv-brand/bin/python apply_watermark.py INPUT OUTPUT --concept 3 [--variant white|color]
                                                       [--opacity 0.65] [--mode auto|post|story|reel]

Placement (same size/position every time, scaled to image width):
  post  (square / 4:5): bottom-right, margin 4% of width
  story (9:16)        : bottom-right, lifted 14% of height so it clears Instagram's reply bar
                        and the lower-middle poll-sticker area
  reel  (9:16)        : top-left (bottom-right is covered by Reels buttons, bottom-left by the caption)
  auto  = story for 9:16 images, post otherwise
Logo max size: 27% of image width x 16% of image width (so wide and tall logos look equal in weight).
Default opacity: 0.65 for the white variant, 0.9 for the full-color variant.
Dependencies: Pillow only (python3 works too).
"""
import argparse, os
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))

def stamp_image(img, concept=3, variant="white", opacity=None, mode="auto"):
    """Return a copy of PIL image `img` with the watermark applied (RGB)."""
    img = img.convert("RGBA")
    W, H = img.size
    if mode == "auto":
        mode = "story" if H / W > 1.6 else "post"
    suffix = "-white" if variant == "white" else ""
    logo = Image.open(os.path.join(HERE, f"logo-concept-{concept}{suffix}.png")).convert("RGBA")
    if opacity is None:
        opacity = 0.65 if variant == "white" else 0.9
    scale = min(0.27 * W / logo.width, 0.16 * W / logo.height)
    logo = logo.resize((round(logo.width * scale), round(logo.height * scale)), Image.LANCZOS)
    a = logo.getchannel("A").point(lambda v: int(v * opacity))
    m = round(0.04 * W)
    if mode == "story":
        x, y = W - m - logo.width, H - round(0.14 * H) - logo.height
    elif mode == "reel":
        x, y = m, round(0.12 * H)
    else:
        x, y = W - m - logo.width, H - m - logo.height
    # soft shadow for legibility on bright backgrounds
    sh = Image.new("RGBA", logo.size, (0, 0, 0, 0)); sh.putalpha(a.point(lambda v: int(v * 0.55)))
    pad = 12
    shc = Image.new("RGBA", (logo.width + 2 * pad, logo.height + 2 * pad), (0, 0, 0, 0))
    shc.paste(sh, (pad, pad)); shc = shc.filter(ImageFilter.GaussianBlur(4))
    img.alpha_composite(shc, (x - pad + 2, y - pad + 3))
    out = logo.copy(); out.putalpha(a)
    img.alpha_composite(out, (x, y))
    return img.convert("RGB")

def stamp(src, dst, concept=3, variant="white", opacity=None, mode="auto"):
    img = stamp_image(Image.open(src), concept, variant, opacity, mode)
    img.save(dst, quality=95) if dst.lower().endswith((".jpg", ".jpeg")) else img.save(dst)
    return dst

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("input"); p.add_argument("output")
    p.add_argument("--concept", type=int, default=3, choices=[1, 2, 3])
    p.add_argument("--variant", default="white", choices=["white", "color"])
    p.add_argument("--opacity", type=float, default=None)
    p.add_argument("--mode", default="auto", choices=["auto", "post", "story", "reel"])
    a = p.parse_args()
    print(stamp(a.input, a.output, a.concept, a.variant, a.opacity, a.mode))
