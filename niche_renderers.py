import os, textwrap
from PIL import Image, ImageDraw, ImageFont

CREAM = (252, 247, 240)
ESPRESSO = (38, 26, 24)
TERRACOTTA = (204, 78, 56)
SAGE = (58, 112, 88)
SAND = (238, 226, 210)
WHITE = (255, 255, 255)

def get_font(size, lang="en"):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def fit_font(draw, txt, max_w=880, start_sz=46):
    for sz in (start_sz, start_sz - 4, start_sz - 8, 28):
        f = get_font(sz)
        tb = draw.textbbox((0, 0), txt, font=f)
        if (tb[2] - tb[0]) <= max_w:
            return f, (tb[2] - tb[0]), (tb[3] - tb[1])
    f = get_font(26)
    tb = draw.textbbox((0, 0), txt, font=f)
    return f, (tb[2] - tb[0]), (tb[3] - tb[1])

def render_hook_cover(title, subtitle, out_png):
    canvas = Image.new("RGB", (1080, 1920), TERRACOTTA)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([(54, 64), (1026, 1856)], radius=48, fill=CREAM)
    draw.rounded_rectangle([(340, 260), (740, 336)], radius=38, fill=TERRACOTTA)
    f_tag = get_font(30)
    draw.text((388, 281), "SMART WOMEN SERIES", font=f_tag, fill=WHITE)
    f_big = get_font(66)
    lines = textwrap.wrap(title, width=16)
    y = 440
    for ln in lines[:4]:
        tb = draw.textbbox((0, 0), ln, font=f_big)
        draw.text(((1080 - (tb[2] - tb[0])) // 2, y), ln, font=f_big, fill=ESPRESSO)
        y += 96
    draw.line([(240, y + 40), (840, y + 40)], fill=TERRACOTTA, width=6)
    f_sub = get_font(38)
    slines = textwrap.wrap(subtitle, width=26)
    sy = y + 95
    for sl in slines[:3]:
        tb = draw.textbbox((0, 0), sl, font=f_sub)
        draw.text(((1080 - (tb[2] - tb[0])) // 2, sy), sl, font=f_sub, fill=SAGE)
        sy += 56
    draw.rounded_rectangle([(230, 1560), (850, 1665)], radius=52, fill=ESPRESSO)
    draw.text((315, 1592), "SAVE THIS FOR LATER", font=get_font(36), fill=CREAM)
    canvas.save(out_png, quality=94)

def render_editorial_card(img_path, title, step_num, total_steps, label_text, tip_text, out_png):
    canvas = Image.new("RGB", (1080, 1920), CREAM)
    draw = ImageDraw.Draw(canvas)
    ft, rw, _ = fit_font(draw, title, 920, 34)
    draw.text(((1080 - rw) // 2, 76), title.upper(), font=ft, fill=SAGE)
    dot_x = 540 - (total_steps * 36) // 2
    for i in range(total_steps):
        col = TERRACOTTA if i < step_num else SAND
        draw.ellipse([(dot_x + i * 36, 134), (dot_x + i * 36 + 20, 154)], fill=col)
    im = Image.open(img_path).convert("RGB")
    tw, th = 960, 1060
    s = max(tw / im.width, th / im.height)
    nw, nh = int(im.width * s), int(im.height * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    l, t = (nw - tw) // 2, (nh - th) // 2
    photo = im.crop((l, t, l + tw, t + th))
    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).rounded_rectangle([(0, 0), (tw, th)], radius=44, fill=255)
    canvas.paste(photo, (60, 195), mask)
    draw.rounded_rectangle([(60, 1295), (1020, 1845)], radius=44, fill=WHITE, outline=SAND, width=4)
    draw.rounded_rectangle([(105, 1335), (345, 1398)], radius=31, fill=TERRACOTTA)
    draw.text((138, 1349), "HACK 0" + str(step_num), font=get_font(30), fill=WHITE)
    fl, _, _ = fit_font(draw, label_text, 860, 48)
    draw.text((105, 1425), label_text, font=fl, fill=ESPRESSO)
    fb = get_font(32)
    blines = textwrap.wrap(tip_text, width=38)
    by = 1510
    for bl in blines[:4]:
        draw.text((105, by), bl, font=fb, fill=(88, 72, 68))
        by += 46
    canvas.save(out_png, quality=94)

def render_niche_summary(niche, lang, title, labels, out_png):
    canvas = Image.new("RGB", (1080, 1920), CREAM)
    draw = ImageDraw.Draw(canvas)
    fh, rw, _ = fit_font(draw, title, 900, 42)
    draw.text(((1080 - rw) // 2, 95), title, font=fh, fill=ESPRESSO)
    draw.text((345, 165), "QUICK RECAP CHECKLIST", font=get_font(28), fill=TERRACOTTA)
    y = 250
    for idx, lbl in enumerate(labels):
        draw.rounded_rectangle([(65, y), (1015, y + 300)], radius=36, fill=WHITE, outline=SAND, width=4)
        draw.ellipse([(105, y + 105), (195, y + 195)], fill=TERRACOTTA)
        draw.text((136, y + 128), str(idx + 1), font=get_font(38), fill=WHITE)
        fl, _, _ = fit_font(draw, lbl, 740, 42)
        draw.text((230, y + 125), lbl, font=fl, fill=ESPRESSO)
        y += 335
    draw.rounded_rectangle([(140, 1680), (940, 1805)], radius=60, fill=SAGE)
    draw.text((235, 1722), "SAVE & SHARE WITH A FRIEND", font=get_font(36), fill=WHITE)
    canvas.save(out_png, quality=94)
