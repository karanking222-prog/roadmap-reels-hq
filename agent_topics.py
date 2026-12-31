import os, requests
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
        "labels": [
            "வெதுவெதுப்பான நீர்",
            "இளம் சூரிய நடை",
            "ஊறவைத்த பாதாம்",
            "ஆழமான மூச்சுப்பயிற்சி",
            "வெறும் வயிற்றில் காபி வேண்டாம்",
            "புரத காலை உணவு",
            "தினசரி இலக்கு திட்டம்"
        ],
        "voice_lines": [
            "காலை எழுந்தவுடன் இரண்டு கிளாஸ் வெதுவெதுப்பான தண்ணீர் குடிப்பது உடலில் உள்ள நச்சுக்களை வெளியேற்றும்.",
            "பத்து நிமிடம் இளம் காலை வெயிலில் நடப்பதால் உடலுக்கு தேவையான வைட்டமின் டி இயற்கையாக கிடைக்கும்.",
            "இரவு ஊறவைத்த ஐந்து பாதாம் மற்றும் இரண்டு வால்நட் சாப்பிடுவது மூளைக்கு நாள் முழுவதும் சுறுசுறுப்பு தரும்.",
            "ஐந்து நிமிடம் ஆழமாக மூச்சை இழுத்து விடுவதால் மன அழுத்தம் குறைந்து கவனம் அதிகரிக்கும்.",
            "எழுந்தவுடன் வெறும் வயிற்றில் காபி அல்லது டீ குடிப்பதை தவிர்த்தால் வயிறு எரிச்சல் ஏற்படாது.",
            "காலை உணவில் முட்டை, பயறு வகைகள் போன்ற புரத உணவுகளை சேர்ப்பது நாள் முழுவதும் சக்தி தரும்.",
            "அன்றைய நாளில் முடிக்க வேண்டிய முக்கிய வேலைகளை இரண்டு நிமிடம் திட்டமிட்டு நாளை தொடங்குங்கள்."
        ],
        "photos": [px(416528), px(1292294), px(1295572), px(3822622), px(312418), px(1640777), px(669615)]
    },
    {
        "id": "home_belly_fitness",
        "niche": "fitness",
        "ta_title": "வீட்டிலேயே 7 எளிய உடற்பயிற்சிகள்",
        "labels": [
            "மெதுவான ஜாகிங்",
            "ஸ்குவாட்ஸ் பயிற்சி",
            "பிளாங்க் பயிற்சி",
            "புஷ் அப் பயிற்சி",
            "லஞ்சஸ் பயிற்சி",
            "ஜம்பிங் ஜாக்ஸ்",
            "ஸ்ட்ரெச்சிங் ஓய்வு"
        ],
        "voice_lines": [
            "உடற்பயிற்சியை தொடங்கும் முன் இரண்டு நிமிடம் மெதுவாக ஜாகிங் செய்து தசைகளை தயார்படுத்துங்கள்.",
            "தினமும் பதினைந்து முறை ஸ்குவாட்ஸ் செய்வது கால் மற்றும் இடுப்பு தசைகளை வலுவாக்கும்.",
            "முப்பது வினாடிகள் பிளாங்க் நிலையில் இருப்பது வயிற்று கொழுப்பை குறைத்து முதுகுக்கு பலம் தரும்.",
            "பன்னிரண்டு முறை சுவர் அல்லது தரையில் புஷ் அப் செய்வது கை மற்றும் தோள்பட்டைக்கு வலிமை சேர்க்கும்.",
            "இரண்டு கால்களையும் மாற்றி பதினைந்து முறை லஞ்சஸ் செய்வது உடல் சமநிலையை மேம்படுத்தும்.",
            "முப்பது வினாடிகள் ஜம்பிங் ஜாக்ஸ் செய்வது இதய துடிப்பை சீராக்கி கலோரிகளை வேகமாக எரிக்கும்.",
            "பயிற்சியின் முடிவில் இரண்டு நிமிடம் உடலை தளர்த்தும் ஸ்ட்ரெச்சிங் செய்து ஆசுவாசப்படுத்துங்கள்."
        ],
        "photos": [px(4056723), px(4498606), px(3823039), px(4162487), px(4498574), px(3768593), px(4056535)]
    },
    {
        "id": "natural_glow_skincare",
        "niche": "skincare",
        "ta_title": "முகம் பளபளக்க 7 இயற்கை வழிகள்",
        "labels": [
            "தினமும் 3 லிட்டர் நீர்",
            "இயற்கை கற்றாழை ஜெல்",
            "கடலை மாவு தயிர் பேக்",
            "சன்ஸ்கிரீன் பாதுகாப்பு",
            "இரவு முக சுத்தம்",
            "வைட்டமின் சி பழங்கள்",
            "8 மணி நேர தூக்கம்"
        ],
        "voice_lines": [
            "தினமும் மூன்று லிட்டர் தண்ணீர் குடிப்பது சருமம் வறண்டு போகாமல் இயற்கையான பொலிவுடன் வைத்திருக்கும்.",
            "சுத்தமான கற்றாழை ஜெல்லை முகத்தில் தடவி பதினைந்து நிமிடம் கழித்து கழுவினால் சருமம் குளிர்ச்சியாகும்.",
            "வாரம் இருமுறை கடலை மாவுடன் தயிர் கலந்து பூசி வந்தால் முகத்தில் உள்ள கருமை நீங்கி பளபளப்பு கூடும்.",
            "வெயிலில் வெளியே செல்லும் முன் சன்ஸ்கிரீன் தடவுவது புற ஊதா கதிர்களில் இருந்து சருமத்தை காக்கும்.",
            "இரவு தூங்கச் செல்லும் முன் முகத்தை மென்மையாக சுத்தம் செய்வது சரும துளைகளை ஆரோக்கியமாக வைத்திருக்கும்.",
            "ஆரஞ்சு, நெல்லிக்காய் போன்ற வைட்டமின் சி பழங்களை உணவில் சேர்ப்பது முகத்திற்கு இயற்கை பிரகாசம் தரும்.",
            "தினமும் ஏழு முதல் எட்டு மணி நேரம் ஆழ்ந்து தூங்குவதே சரும செல்கள் புதுப்பிக்க சிறந்த வழியாகும்."
        ],
        "photos": [px(416528), px(1634502), px(3735657), px(3762879), px(3762466), px(1435735), px(3771069)]
    },
    {
        "id": "natural_hair_growth",
        "niche": "haircare",
        "ta_title": "முடி உதிர்வை தடுக்க 7 இயற்கை குறிப்புகள்",
        "labels": [
            "தேங்காய் எண்ணெய் மசாஜ்",
            "வெந்தய ஹேர் பேக்",
            "கறிவேப்பிலை நெல்லிக்காய்",
            "வெந்நீர் குளியல் தவிர்ப்பு",
            "ஈர முடியில் சீப்பு வேண்டாம்",
            "இரும்புச்சத்து உணவுகள்",
            "தினமும் 10 நிமிட தியானம்"
        ],
        "voice_lines": [
            "வாரம் இருமுறை வெதுவெதுப்பான தேங்காய் எண்ணெயால் தலையில் மசாஜ் செய்வது வேர்க்கால்களுக்கு ரத்த ஓட்டம் தரும்.",
            "ஊறவைத்த வெந்தயத்தை அரைத்து தலையில் தடவி இருபது நிமிடம் ஊறவைத்து கழுவினால் முடி உதிர்வு குறையும்.",
            "கறிவேப்பிலை மற்றும் நெல்லிக்காயை தினசரி உணவில் சேர்ப்பது முடி கருமையாகவும் அடர்த்தியாகவும் வளர உதவும்.",
            "அதிக சூடான நீரில் தலை குளிப்பதை தவிர்த்து சாதாரண நீரை பயன்படுத்துவது முடியின் ஈரப்பதத்தை காக்கும்.",
            "தலை குளித்தவுடன் ஈரமான முடியை உடனடியாக சீப்பால் சீவினால் முடி வேரோடு உடைந்து உதிரும்.",
            "கீரை வகைகள் மற்றும் பேரீச்சம்பழம் போன்ற இரும்புச்சத்து உணவுகள் முடி வளர்ச்சியை உள்ளிருந்து தூண்டும்.",
            "மன அழுத்தத்தை குறைக்க தினமும் பத்து நிமிடம் அமைதியாக தியானம் செய்வது முடி ஆரோக்கியத்திற்கு அவசியம்."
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

def make_zoom_bg(img_path, scale_mult=1.0):
    im = Image.open(img_path).convert("RGB")
    tw, th = 1080, 1920
    base_scale = max(tw / im.width, th / im.height) * scale_mult
    nw, nh = int(im.width * base_scale), int(im.height * base_scale)
    im = im.resize((nw, nh), Image.LANCZOS)
    left = max((nw - tw) // 2, 0)
    top = max((nh - th) // 2, 0)
    return im.crop((left, top, left + tw, top + th))

def draw_shadow_text(draw, pos, txt, font, fill):
    x, y = pos
    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (2, 3)]:
        draw.text((x + dx, y + dy), txt, font=font, fill=(8, 12, 18, 240))
    draw.text((x, y), txt, font=font, fill=fill)

def render_step_overlay(title, step_num, total_steps, label_text, out_path):
    overlay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for y in range(0, 340):
        alpha = int(185 * (1 - y / 340))
        draw.line([(0, y), (1080, y)], fill=(10, 15, 22, alpha))
    for y in range(1320, 1920):
        alpha = int(245 * ((y - 1320) / 600))
        draw.line([(0, y), (1080, y)], fill=(8, 12, 18, alpha))
    f_title = get_tamil_font(40)
    f_badge = get_tamil_font(34)
    f_label = get_tamil_font(54)
    tb = draw.textbbox((0, 0), title, font=f_title)
    tw = min(tb[2] - tb[0] + 72, 980)
    tx1 = (1080 - tw) // 2
    draw.rounded_rectangle([(tx1, 82), (tx1 + tw, 182)], radius=28, fill=(16, 120, 88, 235))
    draw.text((tx1 + 36, 106), title, font=f_title, fill=(255, 255, 255, 255))
    badge_txt = "படி " + str(step_num) + " / " + str(total_steps)
    draw.rounded_rectangle([(60, 1450), (310, 1520)], radius=22, fill=(245, 166, 35, 245))
    draw.text((90, 1463), badge_txt, font=f_badge, fill=(18, 22, 28, 255))
    draw_shadow_text(draw, (62, 1550), label_text, f_label, (255, 255, 255, 255))
    overlay.save(out_path)

def render_summary_frame(title, labels, out_path):
    canvas = Image.new("RGB", (1080, 1920), (14, 34, 42))
    draw = ImageDraw.Draw(canvas)
    f_head = get_tamil_font(42)
    f_item = get_tamil_font(38)
    f_cta = get_tamil_font(40)
    tb = draw.textbbox((0, 0), title, font=f_head)
    tw = min(tb[2] - tb[0] + 72, 980)
    tx1 = (1080 - tw) // 2
    draw.rounded_rectangle([(tx1, 78), (tx1 + tw, 182)], radius=28, fill=(22, 145, 105))
    draw.text((tx1 + 36, 104), title, font=f_head, fill=(255, 255, 255))
    y = 240
    for idx, lbl in enumerate(labels):
        draw.rounded_rectangle([(65, y), (1015, y + 175)], radius=24, fill=(24, 54, 66))
        row_txt = str(idx + 1) + ".  " + lbl
        draw.text((100, y + 60), row_txt, font=f_item, fill=(240, 248, 255))
        y += 198
    cta = "சேமிக்கவும்  |  பகிருங்கள்"
    cb = draw.textbbox((0, 0), cta, font=f_cta)
    cw = cb[2] - cb[0] + 90
    cx1 = (1080 - cw) // 2
