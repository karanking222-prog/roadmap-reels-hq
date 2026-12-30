import os, json, asyncio, subprocess, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
import edge_tts
from playwright.async_api import async_playwright
IST = timezone(timedelta(hours=5, minutes=30))
TODAY = datetime.now(IST).strftime("%Y-%m-%d")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GROQ_KEY = os.environ.get("GROQ_API_KEY", "").strip()
TG_TOKEN = os.environ.get("TG_BOT_TOKEN", "").strip()
TG_CHAT_ID = os.environ.get("TG_CHAT_ID", "").strip()
DOT, SLASH, NL = chr(46), chr(47), chr(10)
HTTPS = "https:" + SLASH + SLASH
NICHES = [
    ("Women's Skincare", "7-Step Clear Skin & Glow Routine in Exact Order", "7 steps • 35 tips • in order", "en-US-AvaNeural", "#f472b6"),
    ("Fitness & Toning", "8-Week Home Fat-Loss & Strength Routine From Zero", "8 weeks • 40 moves • in order", "en-US-AndrewNeural", "#34d399"),
    ("Education & Tech", "How I'd Learn Gen AI & Python in 2027 From Zero", "8 topics • 40 concepts • in order", "en-US-AndrewNeural", "#38bdf8"),
    ("Personal Finance", "8-Step Salary Budget & Wealth Building Plan for 2027", "8 rules • 40 actions • in order", "en-US-AvaNeural", "#facc15")
]
def http_json(url, payload=None, headers=None):
    hdrs = {"User-Agent": "MultiNicheReelsBot/1.0"}
    if payload is not None: hdrs["Content-Type"] = "application/json"
    if headers: hdrs.update(headers)
    req = urllib.request.Request(url, data=(json.dumps(payload).encode("utf-8") if payload is not None else None), headers=hdrs)
    with urllib.request.urlopen(req, timeout=45) as resp: return json.loads(resp.read().decode("utf-8"))
def extract_json(text):
    clean = NL.join(ln for ln in text.strip().splitlines() if not ln.strip().startswith("```")).strip()
    s, e = clean.find("{"), clean.rfind("}")
    return json.loads(clean[s:e+1] if s != -1 and e != -1 else clean)
def generate_guide(niche, title):
    prompt = f"Create a crisp 7-step visual guide for a 26-second vertical Reel in the '{niche}' niche titled: '{title}'. Return ONLY raw JSON with keys: hook (1 short spoken sentence), modules (list of 7 objects, each with num like '01', name like 'Gentle Cleanser', and items: list of 4 short practical bullet strings), outro (1 short spoken sentence encouraging viewers to save the video)."
    if GEMINI_KEY:
        try:
            mdata = http_json(HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models?key=" + GEMINI_KEY)
            models = [m["name"].replace("models/", "") for m in mdata.get("models", list()) if "generateContent" in m.get("supportedGenerationMethods", list()) and "flash" in m["name"].lower()] or ["gemini-2.5-flash", "gemini-2.0-flash"]
            for m in models[:3]:
                try:
                    res = http_json(HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + m + ":generateContent?key=" + GEMINI_KEY, {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.7}})
                    return extract_json(res["candidates"]["content"]["parts"]["text"])
                except Exception as e: print(f"Gemini {m} error:", e)
        except Exception as e: print("Gemini list error:", e)
    if GROQ_KEY:
        try:
            mres = http_json(HTTPS + "api" + DOT + "groq" + DOT + "com" + SLASH + "openai" + SLASH + "v1" + SLASH + "models", headers={"Authorization": "Bearer " + GROQ_KEY})
            models = [m["id"] for m in mres.get("data", list()) if any(k in m["id"].lower() for k in ["llama", "gemma", "qwen"]) and "guard" not in m["id"].lower() and "whisper" not in m["id"].lower()]
            for m in models[:3]:
                try:
                    res = http_json(HTTPS + "api" + DOT + "groq" + DOT + "com" + SLASH + "openai" + SLASH + "v1" + SLASH + "chat" + SLASH + "completions", {"model": m, "messages": [{"role": "user", "content": prompt}], "temperature": 0.7}, headers={"Authorization": "Bearer " + GROQ_KEY})
                    return extract_json(res["choices"]["message"]["content"])
                except Exception as e: print(f"Groq {m} error:", e)
        except Exception as e: print("Groq list error:", e)
    raise RuntimeError("Both Gemini and Groq failed.")
def build_html(niche, title, subtitle, accent, data, active_idx):
    mods = data.get("modules", list())[:7]
    rows = list()
    for i, m in enumerate(mods):
        num = str(m.get("num", f"0{i+1}"))
        name = str(m.get("name", "Step"))
        if active_idx == -1:
            rows.append(f'<div class="card"><span class="badge" style="color:{accent}">{num}</span><span class="mtitle">{name}</span><span class="cnt">{len(m.get("items", list()))}</span></div>')
        elif i == active_idx:
            subs = "".join(f'<div class="sub"><span class="sbadge" style="color:{accent}">{num}.{j+1}</span><span>{it}</span></div>' for j, it in enumerate(m.get("items", list())[:4]))
            rows.append(f'<div class="card active" style="border-color:{accent}"><div class="chead"><span class="badge hi" style="background:{accent};color:#0b0f19">{num} / 07</span><span class="mtitle">{name}</span></div>{subs}</div>')
    body_html = NL.join(rows)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
    body{{margin:0;width:1080px;height:1920px;background:#0b0f19;color:#f8fafc;font-family:Arial,sans-serif;display:flex;flex-direction:column;align-items:center;padding:110px 60px;box-sizing:border-box;}}
    .pill{{background:#1e293b;color:{accent};font-size:28px;font-weight:bold;padding:10px 26px;border-radius:999px;margin-bottom:24px;}}
    .top{{background:#131b2e;border:2px solid #26334d;border-radius:28px;padding:34px 42px;text-align:center;width:100%;box-sizing:border-box;margin-bottom:30px;}}
    h1{{margin:0;font-size:50px;line-height:1.25;color:#ffffff;}}
    .subt{{color:#94a3b8;font-size:30px;margin-top:14px;}}
    .wrap{{width:100%;display:flex;flex-direction:column;gap:22px;}}
    .card{{background:#131b2e;border:2px solid #1e293b;border-radius:22px;padding:28px 34px;display:flex;align-items:center;justify-content:space-between;}}
    .card.active{{flex-direction:column;align-items:stretch;background:#111a2e;padding:42px;}}
    .chead{{display:flex;align-items:center;gap:24px;margin-bottom:34px;border-bottom:2px solid #1e293b;padding-bottom:26px;}}
    .badge{{background:#1e293b;font-weight:bold;font-size:32px;padding:12px 22px;border-radius:14px;margin-right:24px;}}
    .badge.hi{{margin-right:0;}}
    .mtitle{{font-size:40px;font-weight:bold;flex:1;}} .cnt{{color:#64748b;font-size:32px;}}
    .sub{{display:flex;align-items:center;gap:24px;background:#0f172a;padding:28px 30px;border-radius:18px;margin-bottom:20px;font-size:36px;}}
    .sbadge{{background:#1e293b;font-weight:bold;font-size:28px;padding:10px 18px;border-radius:12px;}}
    .foot{{margin-top:auto;color:#64748b;font-size:30px;}}
    </style></head><body>
    <div class="pill">{niche.upper()}</div>
    <div class="top"><h1>{title}</h1><div class="subt">{subtitle}</div></div>
    <div class="wrap">{body_html}</div>
    <div class="foot">Save this guide &bull; Follow for daily tips</div></body></html>"""
async def render_video(niche, title, subtitle, voice, accent, data):
    mods = data.get("modules", list())[:7]
    script_parts = [data.get("hook", title)] + [f"Step {i+1}: {m.get('name', '')}." for i, m in enumerate(mods)] + [data.get("outro", "Save this checklist for later.")]
    comm = edge_tts.Communicate(" ".join(script_parts), voice, rate="+10%")
    await comm.save("voice.mp3")
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", "voice.mp3"]).decode().strip()
    slide_dur = max(float(probe), 15.0) / (len(mods) + 1)
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1080, "height": 1920})
        await page.set_content(build_html(niche, title, subtitle, accent, data, -1))
        await page.screenshot(path="slide_0.png")
        for i in range(len(mods)):
            await page.set_content(build_html(niche, title, subtitle, accent, data, i))
            await page.screenshot(path=f"slide_{i+1}.png")
        await browser.close()
    with open("slides.txt", "w", encoding="utf-8") as f:
        for i in range(len(mods) + 1):
            f.write(f"file 'slide_{i}.png'{NL}duration {slide_dur:.2f}{NL}")
        f.write(f"file 'slide_{len(mods)}.png'{NL}")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "slides.txt", "-i", "voice.mp3", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-shortest", "sample_reel.mp4"], check=True)
def send_telegram_video(filepath, caption):
    boundary = "----MultiNicheBoundary7MA4YWxkTrZu0gW"
    with open(filepath, "rb") as vf: vbytes = vf.read()
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{TG_CHAT_ID}\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"sample_reel.mp4\"\r\nContent-Type: video/mp4\r\n\r\n"
    ).encode("utf-8") + vbytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    url = HTTPS + "api" + DOT + "telegram" + DOT + "org" + SLASH + "bot" + TG_TOKEN + SLASH + "sendVideo"
    req = urllib.request.Request(url, data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as resp: return json.loads(resp.read().decode("utf-8"))
def main():
    niche, title, subtitle, voice, accent = NICHES[0]
    print("Generating sample video:", niche, "-", title)
    data = generate_guide(niche, title)
    asyncio.run(render_video(niche, title, subtitle, voice, accent, data))
    send_telegram_video("sample_reel.mp4", f"Sample Multi-Niche Reel ({niche}){NL}{title}{NL}Watch and confirm if you like this style!")
    print("Sent sample_reel.mp4 to Telegram!")
main()
