DOT, SLASH, NL = chr(46), chr(47), chr(10)
HTTPS = "https:" + SLASH + SLASH
PX = HTTPS + "images" + DOT + "pexels" + DOT + "com" + SLASH + "photos" + SLASH
TAIL = DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080"
NICHES = [
    ("இயற்கை சரும பராமரிப்பு • Natural Skincare", "முகம் இயற்கையாக பொலிவு பெற 7 வழிமுறைகள்", "ta-IN-PallaviNeural", "#fb7185", PX + "3762466/pexels-photo-3762466" + TAIL, [
        ("drinking clean water glass", PX + "1458671/pexels-photo-1458671" + TAIL),
        ("fresh carrots and oranges healthy food", PX + "1640777/pexels-photo-1640777" + TAIL),
        ("fresh green aloe vera plant leaf", PX + "4041392/pexels-photo-4041392" + TAIL),
        ("woman washing face gently with water", PX + "3762466/pexels-photo-3762466" + TAIL),
        ("woman sleeping peacefully in bed", PX + "3771836/pexels-photo-3771836" + TAIL),
        ("woman applying sunscreen lotion outdoors", PX + "5069432/pexels-photo-5069432" + TAIL),
        ("happy woman meditating peacefully morning", PX + "3757954/pexels-photo-3757954" + TAIL)
    ]),
    ("தினசரி ஆரோக்கியம் • Daily Health", "உடல் ஆரோக்கியத்திற்கு 7 காலை பழக்கங்கள்", "ta-IN-PallaviNeural", "#34d399", PX + "4056723/pexels-photo-4056723" + TAIL, [
        ("drinking warm water morning", PX + "1458671/pexels-photo-1458671" + TAIL),
        ("morning yoga stretching mat", PX + "4056723/pexels-photo-4056723" + TAIL),
        ("healthy green salad bowl fruits", PX + "1640777/pexels-photo-1640777" + TAIL),
        ("outdoor morning walk sunlight", PX + "2294361/pexels-photo-2294361" + TAIL),
        ("peaceful meditation breathing", PX + "3757954/pexels-photo-3757954" + TAIL),
        ("restful night sleep bedroom", PX + "3771836/pexels-photo-3771836" + TAIL),
        ("home fitness exercise workout", PX + "4498606/pexels-photo-4498606" + TAIL)
    ])
]
def build_html(niche, title, accent, bg_url, step_pairs, data, mode_idx, scale_val=1.0):
    steps = data.get("steps", list())[:7]
    active = 7 if mode_idx == 7 else mode_idx
    dots = "".join(f'<span class="pdot" style="background:{accent if i <= active else "rgba(255,255,255,0.32)"};width:{"56px" if i == active else "22px"}"></span>' for i in range(len(steps)))
    cur_bg = bg_url if mode_idx in (-1, 7) else step_pairs[mode_idx % len(step_pairs)][1]
    if mode_idx == -1:
        center = f'<div class="intro"><div class="tag" style="color:{accent}">{niche}</div><h1 class="main-h">{title}</h1><div class="line" style="background:{accent}"></div><p class="sub">7 இயற்கை வழிமுறைகள் &bull; முழுமையாக பார்க்கவும்</p></div>'
    elif mode_idx == 7:
        rows = "".join(f'<div class="srow"><img src="{step_pairs[i % len(step_pairs)][1]}"/><span class="snum" style="background:{accent}">0{i+1}</span><span class="stxt">{s.get("short_title", "")}</span></div>' for i, s in enumerate(steps))
        center = f'<div class="summary"><div class="shead" style="color:{accent}">7 படிகள் சுருக்கம் &bull; Save செய்யவும்</div><div class="slist">{rows}</div></div>'
    else:
        s = steps[mode_idx]
        center = f'<div class="step-view"><div class="bignum" style="color:{accent}">0{mode_idx+1}</div><h2 class="stitle">{s.get("short_title", "")}</h2><div class="pill" style="background:{accent}">{s.get("action_tip", "")}</div></div>'
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{box-sizing:border-box;font-family:"Noto Sans Tamil",Arial,sans-serif;}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;background:#090d16;color:#fff;}}.full-bg{{position:absolute;inset:0;background:url("{cur_bg}") center/cover no-repeat;filter:brightness(0.74) saturate(1.15);transform:scale({scale_val:.4f});}}.vignette{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,10,18,0.62) 0%,rgba(6,10,18,0.14) 42%,rgba(6,10,18,0.88) 100%);}}.stage{{position:relative;z-index:2;height:100%;padding:95px 64px 120px;display:flex;flex-direction:column;justify-content:space-between;align-items:center;text-align:center;}}.pdots{{display:flex;gap:14px;align-items:center;}}.pdot{{height:14px;border-radius:999px;}}.intro,.step-view{{width:100%;display:flex;flex-direction:column;align-items:center;margin-bottom:40px;}}.tag{{font-size:32px;font-weight:bold;letter-spacing:1px;margin-bottom:24px;text-shadow:0 4px 16px rgba(0,0,0,0.85);}}.main-h{{font-size:74px;line-height:1.25;margin:0 0 32px;text-shadow:0 6px 28px rgba(0,0,0,0.9);}}.line{{width:140px;height:8px;border-radius:999px;margin-bottom:28px;}}.sub{{font-size:36px;color:rgba(255,255,255,0.92);margin:0;text-shadow:0 4px 16px rgba(0,0,0,0.85);}}.bignum{{font-size:150px;font-weight:900;line-height:1;margin-bottom:20px;text-shadow:0 8px 34px rgba(0,0,0,0.9);}}.stitle{{font-size:68px;line-height:1.25;margin:0 0 32px;text-shadow:0 6px 28px rgba(0,0,0,0.95);}}.pill{{font-size:38px;font-weight:bold;color:#090d16;padding:24px 46px;border-radius:999px;box-shadow:0 16px 40px rgba(0,0,0,0.5);max-width:940px;line-height:1.35;}}.summary{{width:100%;margin-bottom:20px;}}.shead{{font-size:36px;font-weight:bold;margin-bottom:28px;text-shadow:0 4px 16px rgba(0,0,0,0.85);}}.slist{{display:flex;flex-direction:column;gap:18px;width:100%;}}.srow{{display:flex;align-items:center;gap:22px;background:rgba(9,13,22,0.76);backdrop-filter:blur(12px);padding:14px 24px;border-radius:999px;text-align:left;}}.srow img{{width:92px;height:92px;border-radius:50%;object-fit:cover;flex-shrink:0;}}.snum{{font-size:26px;font-weight:bold;color:#090d16;padding:8px 16px;border-radius:999px;}}.stxt{{font-size:34px;font-weight:bold;line-height:1.25;}}</style></head><body><div class="full-bg"></div><div class="vignette"></div><div class="stage"><div class="pdots">{dots}</div>{center}</div></body></html>'
