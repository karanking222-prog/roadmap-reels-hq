DOT, SLASH, NL = chr(46), chr(47), chr(10)
HTTPS = "https:" + SLASH + SLASH
NICHES = [
    ("இயற்கை சரும பராமரிப்பு • Natural Skincare", "முகம் இயற்கையாக பொலிவு பெற 7 வழிமுறைகள்", "ta-IN-PallaviNeural", "#fb7185", "woman skincare natural glow", [
        ("Glass of water", "தண்ணீர் குடியுங்கள்", "தினமும் 3 லிட்டர் தண்ணீர் குடிங்க"),
        ("Carrots and oranges", "சத்தான உணவுகள்", "கேரட் மற்றும் ஆரஞ்சு சாப்பிடுங்க"),
        ("Aloe vera", "கற்றாழை ஜெல்", "இயற்கையான கற்றாழை ஜெல் தடவுங்க"),
        ("Cucumber slices", "வெள்ளரிக்காய் பராமரிப்பு", "கண்களுக்கு குளிர்ச்சியான வெள்ளரி"),
        ("Woman sleeping", "ஆழ்ந்த உறக்கம்", "தினமும் 8 மணிநேரம் நல்ல தூக்கம்"),
        ("Sunscreen", "சன்ஸ்கிரீன் அவசியம்", "வெயிலில் செல்லும்போது சன்ஸ்கிரீன்"),
        ("Meditation yoga", "மன அமைதி", "தினமும் தியானம் செய்து புன்னகையுங்கள்")
    ]),
    ("தினசரி ஆரோக்கியம் • Daily Health", "உடல் ஆரோக்கியத்திற்கு 7 காலை பழக்கங்கள்", "ta-IN-PallaviNeural", "#34d399", "morning yoga wellness", [
        ("Glass of water", "காலை வெறும் வயிற்றில் நீர்", "எழுந்தவுடன் வெதுவெதுப்பான நீர்"),
        ("Surya Namaskar", "சூரிய நமஸ்காரம்", "தினமும் 15 நிமிடம் யோகா பயிற்சி"),
        ("Fresh fruit salad", "சத்தான காலை உணவு", "பழங்கள் மற்றும் நட்ஸ் சாப்பிடுங்க"),
        ("Walking exercise", "காலை நடைப்பயிற்சி", "சுத்தமான காற்றில் 30 நிமிடம் நடை"),
        ("Green tea cup", "மூலிகை தேநீர்", "சர்க்கரை இல்லாத கிரீன் டீ குடிங்க"),
        ("Meditation yoga", "மூச்சுப் பயிற்சி", "மன அழுத்தம் குறைக்க தியானம்"),
        ("Woman sleeping", "சரியான நேர உறக்கம்", "இரவு 10 மணிக்கு உறங்கச் செல்லுங்கள்")
    ])
]
def build_html(niche, title, accent, bg_url, step_items, data, mode_idx):
    steps = data.get("steps", list())[:7]
    active = 7 if mode_idx == 7 else mode_idx
    dots = "".join(f'<span class="pdot" style="background:{accent if i <= active else "rgba(255,255,255,0.32)"};width:{"56px" if i == active else "22px"}"></span>' for i in range(len(steps)))
    cur_img = bg_url if mode_idx in (-1, 7) else step_items[mode_idx % len(step_items)][3]
    if mode_idx == -1:
        center = f'<div class="hero"><div class="img-box"><img src="{cur_img}"/></div><div class="tag" style="color:{accent}">{niche}</div><h1 class="main-h">{title}</h1><p class="sub">7 இயற்கை வழிமுறைகள் &bull; முழுமையாக பார்க்கவும்</p></div>'
    elif mode_idx == 7:
        rows = "".join(f'<div class="srow"><img src="{step_items[i % len(step_items)][3]}"/><span class="snum" style="background:{accent}">0{i+1}</span><span class="stxt">{s.get("short_title", "")}</span></div>' for i, s in enumerate(steps))
        center = f'<div class="summary"><div class="shead" style="color:{accent}">7 படிகள் சுருக்கம் &bull; Save செய்யவும்</div><div class="slist">{rows}</div></div>'
    else:
        s = steps[mode_idx]
        center = f'<div class="hero"><div class="step-tag" style="background:{accent}">படி 0{mode_idx+1} / 07</div><div class="img-box"><img src="{cur_img}"/></div><h2 class="stitle">{s.get("short_title", "")}</h2><div class="pill" style="border-color:{accent}">{s.get("action_tip", "")}</div></div>'
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{box-sizing:border-box;font-family:"Noto Sans Tamil",Arial,sans-serif;}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;background:#090d16;color:#fff;}}.amb-bg{{position:absolute;inset:0;background:url("{cur_img}") center/cover no-repeat;filter:brightness(0.28) blur(22px);transform:scale(1.1);}}.stage{{position:relative;z-index:2;height:100%;padding:85px 54px 100px;display:flex;flex-direction:column;justify-content:space-between;align-items:center;text-align:center;}}.pdots{{display:flex;gap:14px;align-items:center;}}.pdot{{height:14px;border-radius:999px;}}.hero{{width:100%;display:flex;flex-direction:column;align-items:center;}}.step-tag{{font-size:30px;font-weight:bold;color:#090d16;padding:10px 30px;border-radius:999px;margin-bottom:26px;}}.img-box{{width:940px;height:780px;border-radius:36px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,0.65);margin-bottom:36px;background:#111827;}}.img-box img{{width:100%;height:100%;object-fit:cover;}}.tag{{font-size:30px;font-weight:bold;margin-bottom:18px;}}.main-h{{font-size:66px;line-height:1.25;margin:0 0 22px;}}.sub{{font-size:34px;color:rgba(255,255,255,0.86);margin:0;}}.stitle{{font-size:66px;line-height:1.22;margin:0 0 26px;}}.pill{{background:rgba(15,23,42,0.88);border:3px solid;font-size:38px;font-weight:bold;color:#fff;padding:22px 44px;border-radius:999px;max-width:940px;line-height:1.35;}}.summary{{width:100%;}}.shead{{font-size:36px;font-weight:bold;margin-bottom:26px;}}.slist{{display:flex;flex-direction:column;gap:18px;width:100%;}}.srow{{display:flex;align-items:center;gap:22px;background:rgba(15,23,42,0.86);padding:14px 24px;border-radius:999px;text-align:left;}}.srow img{{width:92px;height:92px;border-radius:50%;object-fit:cover;flex-shrink:0;}}.snum{{font-size:26px;font-weight:bold;color:#090d16;padding:8px 16px;border-radius:999px;}}.stxt{{font-size:34px;font-weight:bold;line-height:1.25;}}</style></head><body><div class="amb-bg"></div><div class="stage"><div class="pdots">{dots}</div>{center}</div></body></html>'
