DOT, SLASH, NL = chr(46), chr(47), chr(10)
HTTPS = "https:" + SLASH + SLASH
PX = HTTPS + "images" + DOT + "pexels" + DOT + "com" + SLASH + "photos" + SLASH
TAIL = DOT + "jpeg?auto=compress&cs=tinysrgb&w=900"
NICHES = [
    ("Women's Skincare", "7-Step Clear Skin Routine", "en-US-AvaNeural", "#f43f5e", PX + "3762879/pexels-photo-3762879" + TAIL, [
        PX + "3762879/pexels-photo-3762879" + TAIL, PX + "3762466/pexels-photo-3762466" + TAIL,
        PX + "4465124/pexels-photo-4465124" + TAIL, PX + "3685530/pexels-photo-3685530" + TAIL,
        PX + "3735657/pexels-photo-3735657" + TAIL, PX + "3785147/pexels-photo-3785147" + TAIL,
        PX + "5069432/pexels-photo-5069432" + TAIL
    ]),
    ("Fitness & Toning", "7-Move Home Fat-Loss Plan", "en-US-AndrewNeural", "#10b981", PX + "4162449/pexels-photo-4162449" + TAIL, [
        PX + "4162449/pexels-photo-4162449" + TAIL, PX + "2294361/pexels-photo-2294361" + TAIL,
        PX + "4056723/pexels-photo-4056723" + TAIL, PX + "841130/pexels-photo-841130" + TAIL,
        PX + "1552242/pexels-photo-1552242" + TAIL, PX + "3757954/pexels-photo-3757954" + TAIL,
        PX + "4498606/pexels-photo-4498606" + TAIL
    ]),
    ("Education & Tech", "Learn Gen AI in 7 Simple Steps", "en-US-AndrewNeural", "#38bdf8", PX + "546819/pexels-photo-546819" + TAIL, [
        PX + "546819/pexels-photo-546819" + TAIL, PX + "1181671/pexels-photo-1181671" + TAIL,
        PX + "3861969/pexels-photo-3861969" + TAIL, PX + "574071/pexels-photo-574071" + TAIL,
        PX + "1181244/pexels-photo-1181244" + TAIL, PX + "8386440/pexels-photo-8386440" + TAIL,
        PX + "3183150/pexels-photo-3183150" + TAIL
    ]),
    ("Personal Finance", "7-Rule Smart Money Blueprint", "en-US-AvaNeural", "#f59e0b", PX + "6801648/pexels-photo-6801648" + TAIL, [
        PX + "6801648/pexels-photo-6801648" + TAIL, PX + "4386431/pexels-photo-4386431" + TAIL,
        PX + "259027/pexels-photo-259027" + TAIL, PX + "534216/pexels-photo-534216" + TAIL,
        PX + "6694543/pexels-photo-6694543" + TAIL, PX + "3943716/pexels-photo-3943716" + TAIL,
        PX + "730547/pexels-photo-730547" + TAIL
    ])
]
def build_html(niche, title, accent, bg_url, step_imgs, data, mode_idx):
    steps = data.get("steps", list())[:7]
    active = 7 if mode_idx == 7 else mode_idx
    dots = "".join(f'<span class="pdot" style="background:{accent if i <= active else "rgba(255,255,255,0.28)"};width:{"52px" if i == active else "22px"}"></span>' for i in range(len(steps)))
    if mode_idx == -1:
        center = f'<div class="hero"><div class="cover-wrap" style="border-color:{accent}"><img src="{bg_url}"/></div><div class="kicker" style="color:{accent}">{niche.upper()}</div><h1 class="big-title">{title}</h1><p class="sub-hint">7 Visual Steps + Full Summary at End</p></div>'
        caption = data.get("hook", title)
    elif mode_idx == 7:
        cards = "".join(f'<div class="gcard"><img src="{step_imgs[i % len(step_imgs)]}"/><div class="ginfo"><span class="gnum" style="background:{accent}">0{i+1}</span><strong>{s.get("short_title", "")}</strong></div></div>' for i, s in enumerate(steps))
        center = f'<div class="grid-wrap"><div class="ghead" style="color:{accent}">ALL 7 STEPS AT A GLANCE</div><div class="grid">{cards}</div></div>'
        caption = data.get("outro", "Save this complete 7-step visual guide for later!")
    else:
        s = steps[mode_idx]
        simg = step_imgs[mode_idx % len(step_imgs)]
        center = f'<div class="hero"><div class="step-badge" style="background:{accent}">STEP 0{mode_idx+1} OF 07</div><div class="photo-card" style="border-color:{accent}"><img src="{simg}"/></div><h2 class="step-title">{s.get("short_title", "")}</h2><div class="tip-pill" style="border-color:{accent};color:#fff">{s.get("action_tip", "")}</div></div>'
        caption = s.get("spoken_line", "")
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{box-sizing:border-box;font-family:Arial,sans-serif;}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;background:#090d16;color:#fff;}}.bg{{position:absolute;inset:0;background:url("{bg_url}") center/cover no-repeat;filter:brightness(0.32) blur(12px);transform:scale(1.08);}}.stage{{position:relative;z-index:2;height:100%;padding:90px 56px 110px;display:flex;flex-direction:column;justify-content:space-between;align-items:center;text-align:center;}}.top-bar{{display:flex;flex-direction:column;align-items:center;gap:18px;width:100%;}}.brand{{font-size:28px;font-weight:bold;letter-spacing:3px;color:rgba(255,255,255,0.88);text-transform:uppercase;}}.pdots{{display:flex;gap:14px;align-items:center;}}.pdot{{height:14px;border-radius:999px;}}.hero{{display:flex;flex-direction:column;align-items:center;width:100%;}}.cover-wrap{{width:560px;height:560px;border-radius:44px;overflow:hidden;border:6px solid;box-shadow:0 28px 70px rgba(0,0,0,0.6);margin-bottom:42px;}}.cover-wrap img,.photo-card img{{width:100%;height:100%;object-fit:cover;}}.kicker{{font-size:32px;font-weight:bold;letter-spacing:4px;margin-bottom:18px;}}.big-title{{font-size:74px;line-height:1.12;margin:0 0 24px;}}.sub-hint{{font-size:34px;color:rgba(255,255,255,0.82);margin:0;}}.step-badge{{font-size:30px;font-weight:bold;padding:12px 30px;border-radius:999px;letter-spacing:2px;margin-bottom:28px;}}.photo-card{{width:660px;height:660px;border-radius:42px;overflow:hidden;border:6px solid;box-shadow:0 28px 70px rgba(0,0,0,0.65);margin-bottom:36px;}}.step-title{{font-size:70px;line-height:1.12;margin:0 0 26px;}}.tip-pill{{background:rgba(15,23,42,0.88);border:3px solid;font-size:36px;font-weight:bold;padding:22px 40px;border-radius:999px;max-width:920px;}}.grid-wrap{{width:100%;}}.ghead{{font-size:34px;font-weight:bold;letter-spacing:3px;margin-bottom:26px;}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:20px;width:100%;}}.gcard{{background:rgba(15,23,42,0.92);border:2px solid rgba(255,255,255,0.16);border-radius:22px;overflow:hidden;display:flex;align-items:center;gap:18px;padding:14px;text-align:left;}}.gcard:last-child{{grid-column:1 / -1;justify-content:center;}}.gcard img{{width:118px;height:118px;border-radius:16px;object-fit:cover;flex-shrink:0;}}.ginfo{{display:flex;flex-direction:column;gap:8px;}}.gnum{{font-size:22px;font-weight:bold;padding:4px 12px;border-radius:8px;width:fit-content;}}.ginfo strong{{font-size:30px;line-height:1.2;}}.cap-box{{background:rgba(0,0,0,0.78);border:2px solid rgba(255,255,255,0.2);padding:28px 38px;border-radius:26px;font-size:36px;line-height:1.35;font-weight:600;width:100%;}}</style></head><body><div class="bg"></div><div class="stage"><div class="top-bar"><div class="brand">{niche}</div><div class="pdots">{dots}</div></div>{center}<div class="cap-box">{caption}</div></div></body></html>'
