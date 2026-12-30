import os, json, asyncio, subprocess, urllib.request
from datetime import datetime, timezone, timedelta
import edge_tts
from playwright.async_api import async_playwright
IST = timezone(timedelta(hours=5, minutes=30))
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GROQ_KEY = os.environ.get("GROQ_API_KEY", "").strip()
TG_TOKEN = os.environ.get("TG_BOT_TOKEN", "").strip()
TG_CHAT_ID = os.environ.get("TG_CHAT_ID", "").strip()
DOT, SLASH, NL = chr(46), chr(47), chr(10)
HTTPS = "https:" + SLASH + SLASH
PEXELS = HTTPS + "images" + DOT + "pexels" + DOT + "com" + SLASH + "photos" + SLASH
NICHES = [
    ("Women's Skincare", "7-Step Clear Skin Routine", "en-US-AvaNeural", "#f43f5e", "#ffe4e6", PEXELS + "3762879/pexels-photo-3762879" + DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080"),
    ("Fitness & Toning", "7-Move Home Fat-Loss Plan", "en-US-AndrewNeural", "#10b981", "#d1fae5", PEXELS + "4162449/pexels-photo-4162449" + DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080"),
    ("Education & Tech", "Learn Gen AI in 7 Simple Steps", "en-US-AndrewNeural", "#38bdf8", "#e0f2fe", PEXELS + "546819/pexels-photo-546819" + DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080"),
    ("Personal Finance", "7-Rule Smart Money Blueprint", "en-US-AvaNeural", "#f59e0b", "#fef3c7", PEXELS + "6801648/pexels-photo-6801648" + DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080")
]
ICONS = [
    '<svg viewBox="0 0 64 64" width="130" height="130"><path d="M32 6C32 6 14 26 14 40a18 18 0 0036 0C50 26 32 6 32 6z" fill="ACC" opacity="0.9"/><circle cx="26" cy="38" r="4" fill="#fff" opacity="0.7"/></svg>',
    '<svg viewBox="0 0 64 64" width="130" height="130"><circle cx="32" cy="32" r="22" fill="none" stroke="ACC" stroke-width="6"/><path d="M22 32l7 7 14-14" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/></svg>',
    '<svg viewBox="0 0 64 64" width="130" height="130"><polygon points="32,6 39,24 58,24 43,35 48,54 32,43 16,54 21,35 6,24 25,24" fill="ACC"/></svg>',
    '<svg viewBox="0 0 64 64" width="130" height="130"><rect x="14" y="14" width="36" height="36" rx="10" fill="ACC"/><circle cx="32" cy="32" r="8" fill="#fff"/></svg>',
    '<svg viewBox="0 0 64 64" width="130" height="130"><path d="M32 8l20 10v14c0 13-8.5 24-20 28C20.5 56 12 45 12 32V18L32 8z" fill="ACC"/><path d="M24 32l6 6 11-11" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/></svg>',
    '<svg viewBox="0 0 64 64" width="130" height="130"><circle cx="32" cy="32" r="14" fill="ACC"/><path d="M32 4v8M32 52v8M4 32h8M52 32h8M12 12l6 6M46 46l6 6M52 12l-6 6M18 46l-6 6" stroke="ACC" stroke-width="5" stroke-linecap="round"/></svg>',
    '<svg viewBox="0 0 64 64" width="130" height="130"><path d="M32 54s-20-12.5-20-28a12 12 0 0120-9 12 12 0 0120 9c0 15.5-20 28-20 28z" fill="ACC"/></svg>'
]
def http_json(url, payload=None, headers=None):
    hdrs = {"User-Agent": "VisualReelsBot/3.0"}
    if payload is not None: hdrs["Content-Type"] = "application/json"
    if headers: hdrs.update(headers)
    req = urllib.request.Request(url, data=(json.dumps(payload).encode("utf-8") if payload is not None else None), headers=hdrs)
    with urllib.request.urlopen(req, timeout=45) as resp: return json.loads(resp.read().decode("utf-8"))
def extract_json(text):
    clean = NL.join(ln for ln in text.strip().splitlines() if not ln.strip().startswith("```")).strip()
    s, e = clean.find("{"), clean.rfind("}")
    return json.loads(clean[s:e+1] if s != -1 and e != -1 else clean)
def generate_guide(niche, title):
    prompt = f"Create a super visual, beginner-friendly 7-step Reel in the '{niche}' niche titled: '{title}'. Keep text minimal and punchy. Return ONLY raw JSON with keys: hook (1 short spoken hook under 12 words), steps (list of 7 objects, each with short_title: 2-3 words max like 'Oil Cleanser', action_tip: 1 simple 6-word visual tip like 'Massage on dry skin 60 seconds', and spoken_line: 1 clear spoken sentence under 14 words)."
    if GEMINI_KEY:
        try:
            mdata = http_json(HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models?key=" + GEMINI_KEY)
            models = [m["name"].replace("models/", "") for m in mdata.get("models", list()) if "generateContent" in m.get("supportedGenerationMethods", list()) and "flash" in m["name"].lower() and not any(x in m["name"].lower() for x in ["tts", "image", "audio", "lite-latest"])] or ["gemini-2.5-flash", "gemini-2.0-flash"]
            for m in models[:4]:
                try:
                    res = http_json(HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + m + ":generateContent?key=" + GEMINI_KEY, {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.75}})
                    return extract_json(res["candidates"][0]["content"]["parts"][0]["text"])
                except Exception as e: print(f"Gemini {m} error:", e)
        except Exception as e: print("Gemini list error:", e)
    if GROQ_KEY:
        try:
            mres = http_json(HTTPS + "api" + DOT + "groq" + DOT + "com" + SLASH + "openai" + DOT + "v1" + SLASH + "models", headers={"Authorization": "Bearer " + GROQ_KEY})
            models = [m["id"] for m in mres.get("data", list()) if "llama" in m["id"].lower() and not any(x in m["id"].lower() for x in ["guard", "whisper", "vision"])]
            for m in models[:3]:
                try:
                    res = http_json(HTTPS + "api" + DOT + "groq" + DOT + "com" + SLASH + "openai" + DOT + "v1" + SLASH + "chat" + SLASH + "completions", {"model": m, "messages": [{"role": "user", "content": prompt}], "temperature": 0.75}, headers={"Authorization": "Bearer " + GROQ_KEY})
                    return extract_json(res["choices"][0]["message"]["content"])
                except Exception as e: print(f"Groq {m} error:", e)
        except Exception as e: print("Groq list error:", e)
    raise RuntimeError("Both Gemini and Groq failed.")
def build_html(niche, title, accent, soft_bg, bg_url, data, active_idx):
    steps = data.get("steps", list())[:7]
    dots = "".join(f'<span class="pdot" style="background:{accent if i <= active_idx else "rgba(255,255,255,0.28)"};width:{"54px" if i == active_idx else "22px"}"></span>' for i in range(len(steps)))
    if active_idx == -1:
        icon_svg = ICONS[2].replace("ACC", accent)
        center = f'<div class="hero-intro"><div class="icon-ring" style="background:{soft_bg}">{icon_svg}</div><div class="kicker" style="color:{accent}">{niche.upper()}</div><h1 class="big-title">{title}</h1><p class="sub-hint">7 Visual Steps &bull; Watch in Order</p></div>'
        caption = data.get("hook", title)
    else:
        s = steps[active_idx]
        icon_svg = ICONS[active_idx % len(ICONS)].replace("ACC", accent)
        center = f'<div class="hero-step"><div class="step-num" style="color:{accent}">0{active_idx+1}</div><div class="icon-ring" style="background:{soft_bg}">{icon_svg}</div><h2 class="step-title">{s.get("short_title", "")}</h2><div class="tip-pill" style="background:{accent};color:#ffffff">{s.get("action_tip", "")}</div></div>'
        caption = s.get("spoken_line", "")
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{box-sizing:border-box;font-family:Arial,sans-serif;}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;background:#090d16;color:#fff;}}.bg{{position:absolute;inset:-40px;background:url("{bg_url}") center/cover no-repeat;filter:brightness(0.55) saturate(1.2);}}.grad{{position:absolute;inset:0;background:radial-gradient(circle at 50% 42%,rgba(9,13,22,0.25) 0%,rgba(9,13,22,0.88) 85%);}}.stage{{position:relative;z-index:2;height:100%;padding:100px 64px 120px;display:flex;flex-direction:column;justify-content:space-between;align-items:center;text-align:center;}}.top-bar{{display:flex;flex-direction:column;align-items:center;gap:20px;width:100%;}}.brand{{font-size:28px;font-weight:bold;letter-spacing:3px;color:rgba(255,255,255,0.85);text-transform:uppercase;}}.pdots{{display:flex;gap:14px;align-items:center;}}.pdot{{height:14px;border-radius:999px;}}.hero-intro,.hero-step{{display:flex;flex-direction:column;align-items:center;justify-content:center;width:100%;}}.icon-ring{{width:220px;height:220px;border-radius:50%;display:flex;align-items:center;justify-content:center;box-shadow:0 24px 60px rgba(0,0,0,0.45);margin-bottom:44px;}}.kicker{{font-size:34px;font-weight:bold;letter-spacing:4px;margin-bottom:20px;}}.big-title{{font-size:78px;line-height:1.12;margin:0 0 28px;text-shadow:0 6px 24px rgba(0,0,0,0.55);}}.sub-hint{{font-size:36px;color:rgba(255,255,255,0.82);margin:0;}}.step-num{{font-size:130px;font-weight:900;line-height:1;margin-bottom:24px;text-shadow:0 8px 30px rgba(0,0,0,0.5);}}.step-title{{font-size:74px;line-height:1.12;margin:0 0 34px;text-shadow:0 6px 24px rgba(0,0,0,0.55);}}.tip-pill{{font-size:38px;font-weight:bold;padding:24px 44px;border-radius:999px;box-shadow:0 16px 40px rgba(0,0,0,0.4);max-width:920px;line-height:1.3;}}.cap-box{{background:rgba(0,0,0,0.72);border:2px solid rgba(255,255,255,0.18);padding:30px 42px;border-radius:28px;font-size:38px;line-height:1.38;font-weight:600;color:#ffffff;width:100%;backdrop-filter:blur(10px);}}</style></head><body><div class="bg"></div><div class="grad"></div><div class="stage"><div class="top-bar"><div class="brand">{niche}</div><div class="pdots">{dots}</div></div>{center}<div class="cap-box">{caption}</div></div></body></html>'
async def render_video(niche, title, voice, accent, soft_bg, bg_url, data):
    steps = data.get("steps", list())[:7]
    clips = list()
    segments = [(-1, data.get("hook", title))] + [(i, s.get("spoken_line", "")) for i, s in enumerate(steps)]
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1080, "height": 1920})
        for idx, (step_idx, spoken) in enumerate(segments):
