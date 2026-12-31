import os, textwrap, requests
from PIL import Image, ImageDraw, ImageFont

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH
PEXELS = HTTPS + "images" + DOT + "pexels" + DOT + "com" + SLASH + "photos" + SLASH
FALLBACK_IDS = (1640777, 416528, 3762466, 3822622, 4056723)

def px(pid):
    return PEXELS + str(pid) + SLASH + "pexels-photo-" + str(pid) + DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080"

def get_tamil_font(size):
    for p in ("/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf", "/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def try_fetch(url, out_path):
    hdr = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    try:
        if url:
            r = requests.get(url, headers=hdr, timeout=25)
            if r.status_code == 200 and len(r.content) > 5000:
                with open(out_path, "wb") as f:
                    f.write(r.content)
                Image.open(out_path).verify()
                return True
    except Exception as e:
        print("Photo retry:", url, e)
    return False

def download_photo(url, out_path):
    if try_fetch(url, out_path):
        return
    for fid in FALLBACK_IDS:
        if try_fetch(px(fid), out_path):
            return
    Image.new("RGB", (1080, 1920), (24, 38, 48)).save(out_path)

def make_zoom_bg(img_path, scale_mult=1.0):
    im = Image.open(img_path).convert("RGB")
    tw, th = 1080, 1920
    s = max(tw / im.width, th / im.height) * scale_mult
    nw, nh = int(im.width * s), int(im.height * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    l, t = max((nw - tw) // 2, 0), max((nh - th) // 2, 0)
    return im.crop((l, t, l + tw, t + th))

def draw_shadow_text(draw, pos, txt, font, fill):
    x, y = pos
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 3)):
        draw.text((x + dx, y + dy), txt, font=font, fill=(8, 12, 18, 240))
    draw.text((x, y), txt, font=font, fill=fill)

def fit_title_font(draw, title, max_w=920):
    for sz in (38, 34, 30, 26):
        f = get_tamil_font(sz)
        tb = draw.textbbox((0, 0), title, font=f)
        if (tb[2] - tb[0]) <= max_w:
            return f, (tb[2] - tb[0]), (tb[3] - tb[1])
    f = get_tamil_font(26)
    tb = draw.textbbox((0, 0), title, font=f)
    return f, (tb[2] - tb[0]), (tb[3] - tb[1])

def render_step_overlay(title, step_num, total_steps, label_text, out_path):
    ov = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)
    for y in range(0, 340):
        draw.line([(0, y), (1080, y)], fill=(10, 15, 22, int(185 * (1 - y / 340))))
    for y in range(1280, 1920):
        draw.line([(0, y), (1080, y)], fill=(8, 12, 18, int(245 * ((y - 1280) / 640))))
    ft, raw_w, raw_h = fit_title_font(draw, title, 920)
    tw = raw_w + 68
    tx1 = (1080 - tw) // 2
    draw.rounded_rectangle([(tx1, 82), (tx1 + tw, 182)], radius=28, fill=(16, 120, 88, 235))
    draw.text((tx1 + 34, 82 + (100 - raw_h) // 2 - 4), title, font=ft, fill=(255, 255, 255, 255))
    fb = get_tamil_font(34)
    lines = textwrap.wrap(label_text, width=22)
    fl = get_tamil_font(46 if len(lines) > 1 else 50)
    badge_y = 1410 if len(lines) > 1 else 1455
    draw.rounded_rectangle([(60, badge_y), (310, badge_y + 70)], radius=22, fill=(245, 166, 35, 245))
    draw.text((90, badge_y + 13), "படி " + str(step_num) + " / " + str(total_steps), font=fb, fill=(18, 22, 28, 255))
    ly = badge_y + 92
    for ln in lines[:2]:
        draw_shadow_text(draw, (62, ly), ln, fl, (255, 255, 255, 255))
        ly += 62
    ov.save(out_path)

def render_summary_frame(title, labels, out_path):
    canvas = Image.new("RGB", (1080, 1920), (14, 34, 42))
    draw = ImageDraw.Draw(canvas)
    fh, raw_w, raw_h = fit_title_font(draw, title, 920)
    tw = raw_w + 68
    tx1 = (1080 - tw) // 2
    draw.rounded_rectangle([(tx1, 78), (tx1 + tw, 182)], radius=28, fill=(22, 145, 105))
    draw.text((tx1 + 34, 78 + (104 - raw_h) // 2 - 4), title, font=fh, fill=(255, 255, 255))
    fi, fc = get_tamil_font(35), get_tamil_font(40)
    y = 240
    for idx, lbl in enumerate(labels):
        draw.rounded_rectangle([(65, y), (1015, y + 175)], radius=24, fill=(24, 54, 66))
        draw.text((100, y + 60), str(idx + 1) + ".  " + lbl, font=fi, fill=(240, 248, 255))
        y += 198
    cta = "சேமிக்கவும்  |  பகிருங்கள்"
    cb = draw.textbbox((0, 0), cta, font=fc)
    cw = cb[2] - cb[0] + 90
    cx1 = (1080 - cw) // 2
    draw.rounded_rectangle([(cx1, 1730), (cx1 + cw, 1840)], radius=34, fill=(245, 166, 35))
    draw.text((cx1 + 45, 1760), cta, font=fc, fill=(18, 22, 28))
    canvas.save(out_path, quality=92)
