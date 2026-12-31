import os, textwrap, requests
from PIL import Image, ImageDraw, ImageFont

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH
PEXELS = HTTPS + "images" + DOT + "pexels" + DOT + "com" + SLASH + "photos" + SLASH

def px(pid):
    return PEXELS + str(pid) + SLASH + "pexels-photo-" + str(pid) + DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080"

FALLBACK_IDS = [1640777, 416528, 3762879, 3822622, 4056723]

TOPICS = [
    {
        "id": "morning_detox_habits",
        "niche": "health",
        "ta_title": "காலை 7 ஆரோக்கிய பழக்கங்கள்",
        "en_title": "7 Morning Health Habits",
        "steps": [
            "1. எழுந்தவுடன் 2 கிளாஸ் வெதுவெதுப்பான நீர் குடியுங்கள்",
            "2. 10 நிமிடம் இளம் சூரிய ஒளியில் நடைபயிற்சி செய்யுங்கள்",
            "3. ஊறவைத்த 5 பாதாம் மற்றும் 2 வால்நட் சாப்பிடுங்கள்",
            "4. 5 நிமிடம் ஆழமான மூச்சுப் பயிற்சி செய்யுங்கள்",
            "5. வெறும் வயிற்றில் காபி டீ குடிப்பதை தவிருங்கள்",
            "6. புரதம் நிறைந்த ஆரோக்கிய காலை உணவை எடுங்கள்",
            "7. அன்றைய முக்கிய இலக்குகளை 2 நிமிடம் திட்டமிடுங்கள்"
        ],
        "photos": [px(416528), px(1292294), px(1295572), px(3822622), px(312418), px(1640777), px(669615)]
    },
    {
        "id": "home_belly_fitness",
        "niche": "fitness",
        "ta_title": "வீட்டிலேயே 7 எளிய உடற்பயிற்சிகள்",
        "en_title": "7 Simple Home Fitness Moves",
        "steps": [
            "1. 2 நிமிடம் மெதுவாக ஜாகிங் செய்து உடலை சூடாக்குங்கள்",
            "2. 15 முறை ஸ்குவாட்ஸ் செய்து கால்களை வலுப்படுத்துங்கள்",
            "3. 30 வினாடிகள் பிளாங்க் பயிற்சி வயிற்று தசையை இறுக்கும்",
            "4. 12 முறை சுவர் அல்லது தரை புஷ்-அப் செய்யுங்கள்",
            "5. கால்களை மாற்றி 15 முறை லஞ்சஸ் பயிற்சி செய்யுங்கள்",
            "6. 30 வினாடிகள் ஜம்பிங் ஜாக்ஸ் இதய துடிப்பை சீராக்கும்",
            "7. இறுதியில் 2 நிமிடம் ஸ்ட்ரெச்சிங் செய்து ஓய்வெடுங்கள்"
        ],
        "photos": [px(4056723), px(4498606), px(3823039), px(4162487), px(4498574), px(3768593), px(4056535)]
    },
    {
        "id": "natural_glow_skincare",
        "niche": "skincare",
        "ta_title": "முகம் பளபளக்க 7 இயற்கை வழிகள்",
        "en_title": "7 Natural Glowing Skin Tips",
        "steps": [
            "1. தினமும் 3 லிட்டர் தண்ணீர் குடித்து சருமத்தை ஈரப்பதமாக்குங்கள்",
            "2. சுத்தமான கற்றாழை ஜெல் தடவி 15 நிமிடம் கழித்து கழுவுங்கள்",
            "3. வாரம் இருமுறை கடலை மாவு தயிர் பேக் பயன்படுத்துங்கள்",
            "4. வெளியே செல்லும் முன் சன்ஸ்கிரீன் தடவுவதை மறக்காதீர்கள்",
            "5. இரவு தூங்கும் முன் முகத்தை மென்மையாக சுத்தம் செய்யுங்கள்",
            "6. வைட்டமின் சி நிறைந்த ஆரஞ்சு நெல்லிக்காய் சாப்பிடுங்கள்",
            "7. தினமும் 7 முதல் 8 மணி நேரம் ஆழ்ந்த தூக்கம் அவசியம்"
        ],
        "photos": [px(416528), px(1634502), px(3762879), px(3762466), px(3735657), px(1435735), px(3771069)]
    },
    {
        "id": "natural_hair_growth",
        "niche": "haircare",
        "ta_title": "முடி உதிர்வை தடுக்க 7 இயற்கை குறிப்புகள்",
        "en_title": "7 Natural Haircare Tips",
        "steps": [
            "1. வாரம் இருமுறை வெதுவெதுப்பான தேங்காய் எண்ணெய் மசாஜ் செய்யுங்கள்",
            "2. ஊறவைத்த வெந்தய விழுதை தலையில் தடவி 20 நிமிடம் ஊறவிடுங்கள்",
            "3. கறிவேப்பிலை மற்றும் நெல்லிக்காய் உணவில் தினமும் சேருங்கள்",
            "4. அதிக சூடான நீரில் தலை குளிப்பதை முற்றிலும் தவிருங்கள்",
            "5. ஈரமான முடியில் உடனடியாக சீப்பு போட்டு சீவாதீர்கள்",
            "6. இரும்புச்சத்து நிறைந்த கீரை மற்றும் பேரீச்சம்பழம் சாப்பிடுங்கள்",
            "7. மன அழுத்தத்தை குறைக்க தினமும் 10 நிமிடம் தியானம் செய்யுங்கள்"
        ],
        "photos": [px(3993449), px(4041392), px(1435904), px(3735675), px(3993324), px(1640774), px(3822622)]
    }
]

def get_niche_for_slot(slot, scores):
    pair = ["health", "fitness"] if slot == "morning" else ["skincare", "haircare"]
    s0 = float(scores.get(pair[0], 0))
    s1 = float(scores.get(pair[1], 0))
    return pair[0] if s0 >= s1 else pair[1]

def get_tamil_font(size):
    paths = [
        "/usr/share/fonts/truetype/noto/NotoSansTamil-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansTamil-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    ]
    for p in paths:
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
    img = Image.new("RGB", (1080, 1920), (24, 38, 48))
    img.save(out_path)

def fit_full_bleed(img_path):
    im = Image.open(img_path).convert("RGB")
    tw, th = 1080, 1920
    scale = max(tw / im.width, th / im.height)
    nw, nh = int(im.width * scale), int(im.height * scale)
    im = im.resize((nw, nh), Image.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return im.crop((left, top, left + tw, top + th))

def draw_shadow_text(draw, pos, txt, font, fill):
    x, y = pos
    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (2, 3)]:
        draw.text((x + dx, y + dy), txt, font=font, fill=(8, 12, 18, 235))
    draw.text((x, y), txt, font=font, fill=fill)

def render_step_frame(img_path, title, step_num, total_steps, step_text, out_path):
    canvas = fit_full_bleed(img_path)
    overlay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for y in range(0, 380):
        alpha = int(190 * (1 - y / 380))
        draw.line([(0, y), (1080, y)], fill=(10, 15, 22, alpha))
    for y in range(1220, 1920):
        alpha = int(245 * ((y - 1220) / 700))
        draw.line([(0, y), (1080, y)], fill=(8, 12, 18, alpha))
    f_title = get_tamil_font(42)
    f_badge = get_tamil_font(34)
    f_step = get_tamil_font(48)
    tb = draw.textbbox((0, 0), title, font=f_title)
    tw = min(tb[2] - tb[0] + 72, 980)
    tx1 = (1080 - tw) // 2
    draw.rounded_rectangle([(tx1, 82), (tx1 + tw, 186)], radius=28, fill=(16, 120, 88, 235))
    draw.text((tx1 + 36, 108), title, font=f_title, fill=(255, 255, 255, 255))
    badge_txt = "படி " + str(step_num) + " / " + str(total_steps)
    draw.rounded_rectangle([(60, 1380), (310, 1450)], radius=22, fill=(245, 166, 35, 245))
    draw.text((90, 1393), badge_txt, font=f_badge, fill=(18, 22, 28, 255))
    wrapped = textwrap.wrap(step_text, width=25)
    ty = 1480
    for line in wrapped:
        draw_shadow_text(draw, (62, ty), line, f_step, (255, 255, 255, 255))
        ty += 68
    out = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    out.save(out_path, quality=92)

def render_summary_frame(title, steps, out_path):
    canvas = Image.new("RGB", (1080, 1920), (14, 34, 42))
    draw = ImageDraw.Draw(canvas)
    f_head = get_tamil_font(44)
    f_item = get_tamil_font(34)
    f_cta = get_tamil_font(40)
    tb = draw.textbbox((0, 0), title, font=f_head)
    tw = min(tb[2] - tb[0] + 72, 980)
    tx1 = (1080 - tw) // 2
    draw.rounded_rectangle([(tx1, 78), (tx1 + tw, 186)], radius=28, fill=(22, 145, 105))
    draw.text((tx1 + 36, 106), title, font=f_head, fill=(255, 255, 255))
    y = 235
    for s in steps:
        draw.rounded_rectangle([(55, y), (1025, y + 185)], radius=24, fill=(24, 54, 66))
        lines = textwrap.wrap(s, width=32)
        ly = y + 26
        for ln in lines[:3]:
            draw.text((85, ly), ln, font=f_item, fill=(240, 248, 255))
            ly += 48
        y += 205
    cta = "சேமிக்கவும்  |  பகிருங்கள்"
    cb = draw.textbbox((0, 0), cta, font=f_cta)
    cw = cb[2] - cb[0] + 90
    cx1 = (1080 - cw) // 2
    draw.rounded_rectangle([(cx1, 1730), (cx1 + cw, 1840)], radius=34, fill=(245, 166, 35))
    draw.text((cx1 + 45, 1760), cta, font=f_cta, fill=(18, 22, 28))
    canvas.save(out_path, quality=92)
