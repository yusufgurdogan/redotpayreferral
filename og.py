"""Social share images (1200x630) and PNG icons. Needs Pillow; build.py skips images without it."""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(ROOT, "fonts", "Inter.ttf")

BG = (11, 13, 18)
PANEL = (24, 28, 38)
LINE = (52, 58, 76)
TEXT = (236, 238, 244)
MUTED = (154, 161, 178)
ACCENT = (47, 107, 255)
ACCENT2 = (122, 162, 255)
OK = (62, 207, 142)

W, H = 1200, 630


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(weight)
    return f


def fit(draw, text, max_w, size, weight="Bold", min_size=36):
    while size > min_size:
        f = font(size, weight)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 4
    return font(min_size, weight)


def logo(size):
    """Rounded blue square with a payment card, same as favicon.svg."""
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 14 / 64), fill=ACCENT)
    k = s / 64
    w = int(7 * k)
    d.rounded_rectangle([12 * k, 19 * k, 52 * k, 45 * k], radius=int(5 * k), outline="white", width=int(4.5 * k))
    d.rectangle([12 * k, 26 * k, 52 * k, 31 * k], fill="white")
    d.rounded_rectangle([18 * k, 36 * k, 30 * k, 40 * k], radius=int(2 * k), fill="white")
    return im.resize((size, size), Image.LANCZOS)


def base():
    im = Image.new("RGB", (W, H), BG)
    glow = Image.new("RGB", (W, H), BG)
    g = ImageDraw.Draw(glow)
    g.ellipse([700, -260, 1500, 420], fill=(30, 58, 150))
    g.ellipse([-300, 380, 400, 900], fill=(24, 34, 80))
    glow = glow.filter(ImageFilter.GaussianBlur(140))
    im = Image.blend(im, glow, 0.9)
    d = ImageDraw.Draw(im)
    # subtle grid
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=(18, 21, 29))
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=(18, 21, 29))
    lg = logo(56)
    im.paste(lg, (64, 56), lg)
    d.text((136, 84), "redotpayreferral.com", font=font(30, "SemiBold"), fill=TEXT, anchor="lm")
    return im, d


def link_pill(im, d, link, y, label="Referral code"):
    f_label = font(24, "Medium")
    f_code = font(46, "Bold")
    tw = d.textlength(link, font=f_code)
    x0, x1 = 64, 64 + 48 + tw
    d.text((64, y - 16), label.upper(), font=f_label, fill=MUTED, anchor="ls")
    d.rounded_rectangle([x0, y, x1, y + 84], radius=16, fill=PANEL, outline=ACCENT, width=3)
    d.text((x0 + 24, y + 42), link, font=f_code, fill=TEXT, anchor="lm")
    return x1


def page(path, title, subtitle, code, big=None, big_sub=None, footer=None):
    """Generic share image: title, subtitle, the referral code pill, an optional big number."""
    im, d = base()
    d.text((64, 230), title, font=fit(d, title, W - 128, 84, "ExtraBold"), fill=TEXT, anchor="ls")
    d.text((64, 292), subtitle, font=fit(d, subtitle, W - 128, 34, "Medium", 24), fill=MUTED, anchor="ls")
    x1 = link_pill(im, d, code, 380, "Referral code")
    if big:
        d.text((x1 + 40, 410), big, font=font(72, "ExtraBold"), fill=OK, anchor="lm")
        if big_sub:
            d.text((x1 + 40, 462), big_sub, font=font(26, "Medium"), fill=MUTED, anchor="lm")
    if footer:
        d.text((64, 560), footer, font=fit(d, footer, W - 128, 28, "Medium", 20), fill=ACCENT2, anchor="ls")
    im.save(path, optimize=True)


def country(path, code, name, verdict, color, lines):
    im, d = base()
    d.text((64, 196), "Is RedotPay available in", font=font(34, "SemiBold"), fill=ACCENT2, anchor="ls")
    d.text((64, 290), name + "?", font=fit(d, name + "?", W - 128, 88, "ExtraBold"), fill=TEXT, anchor="ls")
    col = {"ok": OK, "warn": (240, 180, 41), "bad": (244, 96, 96)}[color]
    d.text((64, 360), verdict, font=fit(d, verdict, W - 128, 44, "Bold", 28), fill=col, anchor="ls")
    for i, ln in enumerate(lines[:3]):
        d.text((64, 418 + i * 40), ln, font=font(28, "Medium"), fill=MUTED, anchor="ls")
    if code:
        d.text((W - 64, 580), f"Referral code {code}", font=font(30, "Bold"), fill=TEXT, anchor="rs")
    im.save(path, optimize=True)


def icons(dist):
    for size, name in ((180, "apple-touch-icon.png"), (192, "icon-192.png"), (512, "icon-512.png"), (48, "favicon-48.png")):
        bg = logo(size)
        if name == "apple-touch-icon.png":  # iOS draws its own rounded mask; fill the corners
            sq = Image.new("RGBA", (size, size), ACCENT + (255,))
            sq.alpha_composite(bg)
            bg = sq
        bg.save(os.path.join(dist, name), optimize=True)
    logo(48).save(os.path.join(dist, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
