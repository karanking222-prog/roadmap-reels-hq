DOT, SLASH, NL = chr(46), chr(47), chr(10)
HTTPS = "https:" + SLASH + SLASH
PX = HTTPS + "images" + DOT + "pexels" + DOT + "com" + SLASH + "photos" + SLASH
TAIL = DOT + "jpeg?auto=compress&cs=tinysrgb&w=800"
TOPICS = [
    ("m_health_1", "morning", "Daily Health", "உடல் ஆரோக்கியத்திற்கு 7 காலை பழக்கங்கள்", "#34d399", PX + "4056723/pexels-photo-4056723" + TAIL, [
        ("காலை வெறும் வயிற்றில் நீர்", "எழுந்தவுடன் வெதுவெதுப்பான நீர் குடிங்க", PX + "1458671/pexels-photo-1458671" + TAIL),
        ("சூரிய நமஸ்காரம்", "தினமும் 15 நிமிடம் யோகா பயிற்சி", PX + "4056723/pexels-photo-4056723" + TAIL),
        ("சத்தான காலை உணவு", "பழங்கள் மற்றும் நட்ஸ் சாப்பிடுங்க", PX + "1640777/pexels-photo-1640777" + TAIL),
        ("காலை நடைப்பயிற்சி", "சுத்தமான காற்றில் 30 நிமிடம் நடை", PX + "2294361/pexels-photo-2294361" + TAIL),
        ("மூலிகை தேநீர்", "சர்க்கரை இல்லாத கிரீன் டீ குடிங்க", PX + "1417945/pexels-photo-1417945" + TAIL),
        ("மூச்சுப் பயிற்சி", "மன அழுத்தம் குறைக்க தியானம்", PX + "3822622/pexels-photo-3822622" + TAIL),
        ("சரியான நேர உறக்கம்", "இரவு 10 மணிக்கு உறங்கச் செல்லுங்கள்", PX + "935777/pexels-photo-935777" + TAIL)
    ]),
    ("m_fitness_1", "morning", "Home Fitness", "வீட்டிலேயே உடல் எடை குறைய 7 எளிய வழிகள்", "#38bdf8", PX + "2294361/pexels-photo-2294361" + TAIL, [
        ("தண்ணீர் குடித்தல்", "உணவுக்கு முன் ஒரு கிளாஸ் தண்ணீர்", PX + "1458671/pexels-photo-1458671" + TAIL),
        ("காய்கறி உணவுகள்", "பச்சை காய்கறிகள் அதிகம் சேருங்கள்", PX + "1640777/pexels-photo-1640777" + TAIL),
        ("தினசரி நடைப்பயிற்சி", "வேகமாக 30 நிமிடம் நடைப்பயிற்சி", PX + "2294361/pexels-photo-2294361" + TAIL),
        ("சூரிய நமஸ்காரம்", "காலையில் 10 சுற்று சூரிய நமஸ்காரம்", PX + "4056723/pexels-photo-4056723" + TAIL),
        ("கிரீன் டீ பழக்கம்", "தினமும் இரண்டு வேளை கிரீன் டீ", PX + "1417945/pexels-photo-1417945" + TAIL),
        ("மன அமைதி", "மன அழுத்தம் இல்லாமல் மகிழ்ச்சியா இருங்க", PX + "3822622/pexels-photo-3822622" + TAIL),
        ("ஆழ்ந்த தூக்கம்", "தினமும் 8 மணிநேரம் நல்ல உறக்கம்", PX + "935777/pexels-photo-935777" + TAIL)
    ]),
    ("e_skin_1", "evening", "Women Skincare", "முகம் இயற்கையாக பொலிவு பெற 7 வழிமுறைகள்", "#fb7185", PX + "3762466/pexels-photo-3762466" + TAIL, [
        ("தண்ணீர் குடியுங்கள்", "தினமும் 3 லிட்டர் தண்ணீர் குடிங்க", PX + "1458671/pexels-photo-1458671" + TAIL),
        ("சத்தான உணவுகள்", "கேரட் மற்றும் ஆரஞ்சு சாப்பிடுங்க", PX + "1640777/pexels-photo-1640777" + TAIL),
        ("கற்றாழை ஜெல்", "இயற்கையான கற்றாழை ஜெல் தடவுங்க", PX + "1634502/pexels-photo-1634502" + TAIL),
        ("முகத்தைக் கழுவுதல்", "தினமும் முகத்தை மென்மையா கழுவுங்க", PX + "3762466/pexels-photo-3762466" + TAIL),
        ("ஆழ்ந்த உறக்கம்", "தினமும் 8 மணிநேரம் நல்ல தூக்கம்", PX + "935777/pexels-photo-935777" + TAIL),
        ("சன்ஸ்கிரீன் அவசியம்", "வெயிலில் சன்ஸ்கிரீன் தடவுங்கள்", PX + "3685530/pexels-photo-3685530" + TAIL),
        ("மன அமைதி", "தினமும் தியானம் செய்து புன்னகையுங்கள்", PX + "3822622/pexels-photo-3822622" + TAIL)
    ]),
    ("e_hair_1", "evening", "Natural Haircare", "கூந்தல் அடர்த்தியாக வளர 7 இயற்கை குறிப்புகள்", "#f59e0b", PX + "1634502/pexels-photo-1634502" + TAIL, [
        ("கற்றாழை பராமரிப்பு", "வாரத்திற்கு இருமுறை கற்றாழை ஜெல்", PX + "1634502/pexels-photo-1634502" + TAIL),
        ("சத்தான உணவு", "கீரை மற்றும் நட்ஸ் தினமும் சாப்பிடுங்க", PX + "1640777/pexels-photo-1640777" + TAIL),
        ("தண்ணீர் அவசியம்", "உடல் நீர்ச்சத்துடன் இருக்க தண்ணீர் குடிங்க", PX + "1458671/pexels-photo-1458671" + TAIL),
        ("மென்மையான அலசல்", "குளிர்ந்த நீரில் கூந்தலை அலசுங்கள்", PX + "3762466/pexels-photo-3762466" + TAIL),
        ("மூலிகை தேநீர்", "ஆன்டி-ஆக்ஸிடன்ட் நிறைந்த கிரீன் டீ", PX + "1417945/pexels-photo-1417945" + TAIL),
        ("மன அழுத்தம் தவிர்ப்பு", "தியானம் மூலம் மன அமைதி பெறுங்கள்", PX + "3822622/pexels-photo-3822622" + TAIL),
        ("நல்ல இரவு உறக்கம்", "தினமும் 8 மணிநேரம் ஆழ்ந்த தூக்கம்", PX + "935777/pexels-photo-935777" + TAIL)
    ])
]
def build_html(niche, title, accent, bg_src, step_items, data, mode_idx):
    steps = data.get("steps", list())[:7]
    active = 7 if mode_idx == 7 else mode_idx
    dots = "".join(f'<span class="pdot" style="background:{accent if i <= active else "rgba(255,255,255,0.32)"};width:{"56px" if i == active else "22px"}"></span>' for i in range(len(steps)))
    cur_bg = bg_src if mode_idx in (-1, 7) else step_items[mode_idx % len(step_items)][2]
    if mode_idx == -1:
        center = f'<div class="intro"><div class="tag" style="color:{accent}">{niche}</div><h1 class="main-h">{title}</h1><div class="line" style="background:{accent}"></div><p class="sub">7 இயற்கை வழிமுறைகள் &bull; முழுமையாக பார்க்கவும்</p></div>'
    elif mode_idx == 7:
        rows = "".join(f'<div class="srow"><img src="{step_items[i % len(step_items)][2]}"/><span class="snum" style="background:{accent}">0{i+1}</span><span class="stxt">{s.get("short_title", "")}</span></div>' for i, s in enumerate(steps))
        center = f'<div class="summary"><div class="shead" style="color:{accent}">7 படிகள் சுருக்கம் &bull; Subscribe &amp; Save</div><div class="slist">{rows}</div></div>'
    else:
        s = steps[mode_idx]
        center = f'<div class="step-view"><div class="bignum" style="color:{accent}">0{mode_idx+1}</div><h2 class="stitle">{s.get("short_title", "")}</h2><div class="pill" style="background:{accent}">{s.get("action_tip", "")}</div></div>'
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{box-sizing:border-box;font-family:"Noto Sans Tamil",Arial,sans-serif;}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;background:#090d16;color:#fff;}}.full-bg{{position:absolute;inset:0;background:url("{cur_bg}") center/cover no-repeat;filter:brightness(0.76) saturate(1.15);}}.vignette{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,10,18,0.62) 0%,rgba(6,10,18,0.12) 42%,rgba(6,10,18,0.88) 100%);}}.stage{{position:relative;z-index:2;height:100%;padding:95px 64px 120px;display:flex;flex-direction:column;justify-content:space-between;align-items:center;text-align:center;}}.pdots{{display:flex;gap:14px;align-items:center;}}.pdot{{height:14px;border-radius:999px;}}.intro,.step-view{{width:100%;display:flex;flex-direction:column;align-items:center;margin-bottom:40px;}}.tag{{font-size:32px;font-weight:bold;letter-spacing:1px;margin-bottom:24px;text-shadow:0 4px 16px rgba(0,0,0,0.85);}}.main-h{{font-size:74px;line-height:1.25;margin:0 0 32px;text-shadow:0 6px 28px rgba(0,0,0,0.9);}}.line{{width:140px;height:8px;border-radius:999px;margin-bottom:28px;}}.sub{{font-size:36px;color:rgba(255,255,255,0.92);margin:0;text-shadow:0 4px 16px rgba(0,0,0,0.85);}}.bignum{{font-size:150px;font-weight:900;line-height:1;margin-bottom:20px;text-shadow:0 8px 34px rgba(0,0,0,0.9);}}.stitle{{font-size:68px;line-height:1.25;margin:0 0 32px;text-shadow:0 6px 28px rgba(0,0,0,0.95);}}.pill{{background:rgba(15,23,42,0.88);border:3px solid;font-size:35px;font-weight:bold;color:#fff;padding:22px 38px;border-radius:999px;max-width:940px;line-height:1.35;word-wrap:break-word;}}.summary{{width:100%;}}.shead{{font-size:36px;font-weight:bold;margin-bottom:26px;}}.slist{{display:flex;flex-direction:column;gap:18px;width:100%;}}.srow{{display:flex;align-items:center;gap:22px;background:rgba(15,23,42,0.86);padding:14px 24px;border-radius:999px;text-align:left;}}.srow img{{width:92px;height:92px;border-radius:50%;object-fit:cover;flex-shrink:0;}}.snum{{font-size:26px;font-weight:bold;color:#090d16;padding:8px 16px;border-radius:999px;}}.stxt{{font-size:34px;font-weight:bold;line-height:1.25;}}</style></head><body><div class="full-bg"></div><div class="vignette"></div><div class="stage"><div class="pdots">{dots}</div>{center}</div></body></html>'
