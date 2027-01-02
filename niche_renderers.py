import os, textwrap
from PIL import Image, ImageDraw, ImageFont

THEMES = {
    "health":   {"hdr": (14, 118, 86, 238),  "acc": (245, 166, 35, 245), "bg": (12, 32, 38), "style": "emerald"},
    "fitness":  {"hdr": (185, 42, 42, 238),  "acc": (255, 195, 0, 248),  "bg": (28, 16, 22), "style": "timer"},
    "skincare": {"hdr": (156, 68, 98, 235),  "acc": (248, 196, 168, 245),"bg": (38, 20, 28), "style": "minimal"},
    "haircare": {"hdr": (34, 96, 58, 238),   "acc": (235, 178, 52, 245), "bg": (16, 34, 24), "style": "botanical"},
    "ai_tools": {"hdr": (14, 74, 138, 240),  "acc": (0, 212, 255, 245),  "bg": (10, 18, 34), "style": "hud"},
    "finance":  {"hdr": (20, 52, 92, 242),   "acc": (235, 182, 48, 248), "bg": (12, 24, 44), "style": "ticker"}
}

def get_font(size, lang="ta"):
    ta_paths = ("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf")
    en_paths = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")
    paths = (ta_paths + en_paths) if lang == "ta" else (en_paths + ta_paths)
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def fit_font(draw, txt, lang, max_w=910, start_sz=40):
    for sz in (start_sz, start_sz - 4, start_sz - 8, 26):
        f = get_font(sz, lang)
        tb = draw.textbbox((0, 0), txt, font=f)
        if (tb[2] - tb[0]) <= max_w:
            return f, (tb[2] - tb[0]), (tb[3] - tb[1])
    f = get_font(24, lang)
    tb = draw.textbbox((0, 0), txt, font=f)
    return f, (tb[2] - tb[0]), (tb[3] - tb[1])

def shadow_text(draw, pos, txt, font, fill):
    x, y = pos
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 3)):
        draw.text((x + dx, y + dy), txt, font=font, fill=(6, 10, 16, 242))
    draw.text((x, y), txt, font=font, fill=fill)

def render_niche_overlay(niche, lang, title, step_num, total_steps, label_text, out_png):
    th = THEMES.get(niche, THEMES["health"])
    ov = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)
    for y in range(0, 320):
        draw.line([(0, y), (1080, y)], fill=(8, 12, 18, int(185 * (1 - y / 320))))
    for y in range(1260, 1920):
        draw.line([(0, y), (1080, y)], fill=(6, 10, 16, int(248 * ((y - 1260) / 660))))
    ft, rw, rh = fit_font(draw, title, lang, 910, 40)
    tw = rw + 68
    tx1 = (1080 - tw) // 2
    rad = 8 if th["style"] in ("hud", "ticker") else 28
    draw.rounded_rectangle([(tx1, 78), (tx1 + tw, 178)], radius=rad, fill=th["hdr"])
    if th["style"] == "hud":
        draw.rounded_rectangle([(tx1, 78), (tx1 + tw, 178)], radius=rad, outline=th["acc"], width=3)
    draw.text((tx1 + 34, 78 + (100 - rh) // 2 - 4), title, font=ft, fill=(255, 255, 255, 255))
    if th["style"] == "timer":
        prog_w = int(960 * (step_num / max(total_steps, 1)))
        draw.rounded_rectangle([(60, 200), (1020, 218)], radius=9, fill=(255, 255, 255, 70))
        draw.rounded_rectangle([(60, 200), (60 + prog_w, 218)], radius=9, fill=th["acc"])
    fb = get_font(32, lang)
    badge = ("STEP " + str(step_num) + "/" + str(total_steps)) if lang == "en" else ("படி " + str(step_num) + " / " + str(total_steps))
    lines = textwrap.wrap(label_text, width=22)
    fl = get_font(46 if len(lines) > 1 else 52, lang)
    by = 1405 if len(lines) > 1 else 1450
    draw.rounded_rectangle([(60, by), (315, by + 68)], radius=rad, fill=th["acc"])
    draw.text((88, by + 13), badge, font=fb, fill=(14, 18, 24, 255))
    ly = by + 90
    for ln in lines[:2]:
        shadow_text(draw, (62, ly), ln, fl, (255, 255, 255, 255))
        ly += 62
    ov.save(out_png)

def render_niche_summary(niche, lang, title, labels, out_png):
    th = THEMES.get(niche, THEMES["health"])
    canvas = Image.new("RGB", (1080, 1920), th["bg"])
    draw = ImageDraw.Draw(canvas)
    fh, rw, rh = fit_font(draw, title, lang, 910, 40)
    tw = rw + 68
    tx1 = (1080 - tw) // 2
    rad = 10 if th["style"] in ("hud", "ticker") else 28
    draw.rounded_rectangle([(tx1, 78), (tx1 + tw, 182)], radius=rad, fill=th["hdr"][:3])
    draw.text((tx1 + 34, 78 + (104 - rh) // 2 - 4), title, font=fh, fill=(255, 255, 255))
    fi, fc = get_font(35, lang), get_font(38, lang)
    y = 240
    card_bg = tuple(min(c + 18, 255) for c in th["bg"])
    for idx, lbl in enumerate(labels):
        draw.rounded_rectangle([(65, y), (1015, y + 175)], radius=rad, fill=card_bg)
        draw.text((100, y + 60), str(idx + 1) + ".  " + lbl, font=fi, fill=(242, 248, 255))
        y += 198
    cta = "SAVE & SHARE  |  FOLLOW FOR MORE" if lang == "en" else "சேமிக்கவும்  |  பகிருங்கள்"
    cb = draw.textbbox((0, 0), cta, font=fc)
    cw = cb[2] - cb[0] + 84
    cx1 = (1080 - cw) // 2
    draw.rounded_rectangle([(cx1, 1730), (cx1 + cw, 1840)], radius=rad, fill=th["acc"][:3])
    draw.text((cx1 + 42, 1762), cta, font=fc, fill=(14, 18, 24))
    canvas.save(out_png, quality=92)
