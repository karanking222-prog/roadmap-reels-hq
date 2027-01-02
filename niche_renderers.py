import os, textwrap
from PIL import Image, ImageDraw, ImageFont

DARK = (10, 12, 18)
GOLD = (255, 196, 36)
CRIMSON = (220, 38, 68)
WHITE = (255, 255, 255)

def get_font(size):
    for p in ("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def fit_font(draw, txt, max_w=900, start_sz=46):
    for sz in (start_sz, start_sz - 4, start_sz - 8, 28):
        f = get_font(sz)
        tb = draw.textbbox((0, 0), txt, font=f)
        if (tb[2] - tb[0]) <= max_w:
            return f, (tb[2] - tb[0]), (tb[3] - tb[1])
    f = get_font(26)
    tb = draw.textbbox((0, 0), txt, font=f)
    return f, (tb[2] - tb[0]), (tb[3] - tb[1])

def shadow_text(draw, pos, txt, font, fill):
    x, y = pos
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (3, 4)):
        draw.text((x + dx, y + dy), txt, font=font, fill=(0, 0, 0, 245))
    draw.text((x, y), txt, font=font, fill=fill)

def render_hook_cover(title, subtitle, out_png):
    canvas = Image.new("RGB", (1080, 1920), DARK)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([(36, 48), (1044, 1872)], outline=GOLD, width=5)
    tag = "இன்றே முயற்சி செய்து பாருங்கள்!"
    ft, tw, _ = fit_font(draw, tag, 820, 34)
    bw = tw + 80
    bx1 = (1080 - bw) // 2
    draw.rounded_rectangle([(bx1, 280), (bx1 + bw, 366)], radius=18, fill=CRIMSON)
    draw.text((bx1 + 40, 302), tag, font=ft, fill=WHITE)
    f_big = get_font(60)
    lines = textwrap.wrap(title, width=17)
    y = 470
    for ln in lines[:4]:
        tb = draw.textbbox((0, 0), ln, font=f_big)
        draw.text(((1080 - (tb[2] - tb[0])) // 2, y), ln, font=f_big, fill=GOLD)
        y += 96
    f_sub = get_font(38)
    slines = textwrap.wrap(subtitle, width=25)
    sy = y + 70
    for sl in slines[:3]:
        tb = draw.textbbox((0, 0), sl, font=f_sub)
        draw.text(((1080 - (tb[2] - tb[0])) // 2, sy), sl, font=f_sub, fill=WHITE)
        sy += 58
    canvas.save(out_png, quality=94)

def render_editorial_card(img_path, title, step_num, total_steps, label_text, tip_text, out_png):
    im = Image.open(img_path).convert("RGB")
    tw, th = 1080, 1920
    s = max(tw / im.width, th / im.height)
    nw, nh = int(im.width * s), int(im.height * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    l, t = (nw - tw) // 2, (nh - th) // 2
    bg = im.crop((l, t, l + tw, t + th)).convert("RGBA")
    ov = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)
    for y in range(0, 420):
        draw.line([(0, y), (1080, y)], fill=(8, 10, 16, int(220 * (1 - y / 420))))
    for y in range(1180, 1920):
        draw.line([(0, y), (1080, y)], fill=(8, 10, 16, int(250 * ((y - 1180) / 740))))
    ft, rw, _ = fit_font(draw, title, 940, 34)
    draw.text(((1080 - rw) // 2, 82), title, font=ft, fill=GOLD)
    badge = "ரகசியம் " + str(step_num) + " / " + str(total_steps)
    fb, bw, _ = fit_font(draw, badge, 400, 32)
    draw.rounded_rectangle([(64, 1360), (64 + bw + 60, 1432)], radius=16, fill=CRIMSON)
    draw.text((94, 1376), badge, font=fb, fill=WHITE)
    fl, _, _ = fit_font(draw, label_text, 940, 56)
    shadow_text(draw, (64, 1465), label_text, fl, GOLD)
    fbod = get_font(34)
    blines = textwrap.wrap(tip_text, width=32)
    by = 1560
    for bl in blines[:3]:
        shadow_text(draw, (64, by), bl, fbod, WHITE)
        by += 52
    Image.alpha_composite(bg, ov).convert("RGB").save(out_png, quality=94)

def render_niche_summary(niche, lang, title, labels, out_png):
    canvas = Image.new("RGB", (1080, 1920), DARK)
    draw = ImageDraw.Draw(canvas)
    fh, rw, _ = fit_font(draw, title, 920, 40)
    draw.text(((1080 - rw) // 2, 105), title, font=fh, fill=GOLD)
    y = 280
    for idx, lbl in enumerate(labels):
        draw.rounded_rectangle([(65, y), (1015, y + 340)], radius=24, fill=(22, 26, 38), outline=GOLD, width=3)
        draw.rounded_rectangle([(100, y + 120), (190, y + 210)], radius=16, fill=CRIMSON)
        draw.text((132, y + 142), str(idx + 1), font=get_font(40), fill=WHITE)
        fl, _, _ = fit_font(draw, lbl, 750, 44)
        draw.text((225, y + 140), lbl, font=fl, fill=WHITE)
        y += 385
    cta = "சேமித்து வையுங்கள்  |  பகிருங்கள்"
    fc, cw, _ = fit_font(draw, cta, 860, 38)
    cbw = cw + 90
    cx1 = (1080 - cbw) // 2
    draw.rounded_rectangle([(cx1, 1680), (cx1 + cbw, 1805)], radius=22, fill=GOLD)
    draw.text((cx1 + 45, 1718), cta, font=fc, fill=DARK)
    canvas.save(out_png, quality=94)
