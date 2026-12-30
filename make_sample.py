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
    ("Women's Skincare", "7-Step Clear Skin & Glow Routine in Exact Order", "en-US-AvaNeural", "#be185d", "#fdf2f8", "rgba(255,255,255,0.92)", "#1f2937", PEXELS + "3762879/pexels-photo-3762879" + DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080"),
    ("Fitness & Toning", "7-Move Home Fat-Loss & Core Routine — No Gym Needed", "en-US-AndrewNeural", "#059669", "#ecfdf5", "rgba(15,23,42,0.88)", "#f8fafc", PEXELS + "4162449/pexels-photo-4162449" + DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080"),
    ("Education & Tech", "How I'd Master Gen AI & Python in 2027 From Zero", "en-US-AndrewNeural", "#0284c7", "#f0f9ff", "rgba(11,15,25,0.90)", "#f8fafc", PEXELS + "546819/pexels-photo-546819" + DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080"),
    ("Personal Finance", "7-Rule Salary Blueprint to Build Real Wealth in 2027", "en-US-AvaNeural", "#b45309", "#fffbeb", "rgba(17,24,39,0.90)", "#f8fafc", PEXELS + "6801648/pexels-photo-6801648" + DOT + "jpeg?auto=compress&cs=tinysrgb&w=1080")
]
def http_json(url, payload=None, headers=None):
    hdrs = {"User-Agent": "CreativeReelsBot/2.0"}
    if payload is not None: hdrs["Content-Type"] = "application/json"
    if headers: hdrs.update(headers)
    req = urllib.request.Request(url, data=(json.dumps(payload).encode("utf-8") if payload is not None else None), headers=hdrs)
    with urllib.request.urlopen(req, timeout=45) as resp: return json.loads(resp.read().decode("utf-8"))
def extract_json(text):
    clean = NL.join(ln for ln in text.strip().splitlines() if not ln.strip().startswith("```")).strip()
    s, e = clean.find("{"), clean.rfind("}")
    return json.loads(clean[s:e+1] if s != -1 and e != -1 else clean)
def generate_guide(niche, title):
    prompt = f"Create a high-retention 7-step visual Reel guide in the '{niche}' niche titled: '{title}'. Return ONLY raw JSON with keys: hook (1 punchy spoken sentence), steps (list of 7 objects, each with step_num '01'..'07', name like 'Oil-Based Cleanser', tag like 'AM + PM • 60 Sec' or 'Key Active: Niacinamide', spoken_line: 1 natural spoken sentence explaining WHY this step matters, and points: list of 3 crisp visual bullet takeaways), outro (1 short spoken CTA to save this guide)."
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
def build_html(niche, title, accent, soft_bg, card_bg, txt_col, bg_url, data, active_idx):
    steps = data.get("steps", list())[:7]
    pct = int(((active_idx + 1) / max(len(steps), 1)) * 100) if active_idx >= 0 else 10
    if active_idx == -1:
        items_html = "".join(f'<div class="mini"><span class="mnum" style="background:{accent};color:#fff">{s.get("step_num", f"0{i+1}")}</span><div class="mtxt"><strong>{s.get("name", "")}</strong><small>{s.get("tag", "")}</small></div></div>' for i, s in enumerate(steps))
        center_html = f'<div class="overview"><div class="otitle">COMPLETE 7-STEP ORDER</div>{items_html}</div>'
    else:
        s = steps[active_idx]
        bullets = "".join(f'<div class="bitem"><span class="dot" style="background:{accent}"></span><span>{pt}</span></div>' for pt in s.get("points", list())[:3])
        center_html = f'<div class="hero"><div class="ring-row"><div class="step-pill" style="background:{accent};color:#fff">STEP {s.get("step_num", f"0{active_idx+1}")} OF 07</div><div class="tag-pill" style="border-color:{accent};color:{accent}">{s.get("tag", "")}</div></div><h2 class="sname">{s.get("name", "")}</h2><p class="why">"{s.get("spoken_line", "")}"</p><div class="blist">{bullets}</div><div class="pbar"><div class="pfill" style="width:{pct}%;background:{accent}"></div></div></div>'
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>*{{box-sizing:border-box;font-family:Arial,sans-serif;}}body{{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;background:#111;}}.bg{{position:absolute;inset:-40px;background:url("{bg_url}") center/cover no-repeat;filter:brightness(0.72) saturate(1.15);}}.shade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0.45) 0%,rgba(0,0,0,0.25) 45%,rgba(0,0,0,0.75) 100%);}}.shell{{position:relative;z-index:2;height:100%;padding:95px 56px;display:flex;flex-direction:column;justify-content:space-between;}}.hdr{{background:{card_bg};color:{txt_col};border-radius:30px;padding:34px 40px;box-shadow:0 20px 50px rgba(0,0,0,0.28);backdrop-filter:blur(14px);}}.npill{{display:inline-block;background:{soft_bg};color:{accent};font-weight:bold;font-size:26px;padding:10px 24px;border-radius:999px;letter-spacing:1.5px;margin-bottom:16px;}}h1{{margin:0;font-size:48px;line-height:1.22;}}.overview,.hero{{background:{card_bg};color:{txt_col};border-radius:34px;padding:42px;box-shadow:0 24px 60px rgba(0,0,0,0.32);backdrop-filter:blur(16px);}}.otitle{{font-size:28px;font-weight:bold;letter-spacing:2px;color:{accent};margin-bottom:24px;text-align:center;}}.mini{{display:flex;align-items:center;gap:22px;padding:20px 24px;border-radius:20px;background:{soft_bg};margin-bottom:16px;}}.mnum{{font-size:30px;font-weight:bold;padding:12px 20px;border-radius:14px;}}.mtxt{{display:flex;flex-direction:column;}}.mtxt strong{{font-size:34px;color:#111827;}}.mtxt small{{font-size:24px;color:#6b7280;margin-top:4px;}}.ring-row{{display:flex;justify-content:space-between;align-items:center;gap:16px;margin-bottom:28px;flex-wrap:wrap;}}.step-pill{{font-size:28px;font-weight:bold;padding:12px 26px;border-radius:999px;}}.tag-pill{{font-size:26px;font-weight:bold;padding:10px 22px;border-radius:999px;border:2px solid;}}.sname{{margin:0 0 20px 0;font-size:58px;line-height:1.15;}}.why{{font-size:34px;line-height:1.4;font-style:italic;opacity:0.9;margin:0 0 34px 0;padding-left:20px;border-left:6px solid {accent};}}.blist{{display:flex;flex-direction:column;gap:20px;margin-bottom:36px;}}.bitem{{display:flex;align-items:center;gap:22px;background:{soft_bg};color:#111827;padding:24px 28px;border-radius:20px;font-size:34px;font-weight:600;}}.dot{{width:18px;height:18px;border-radius:50%;flex-shrink:0;}}.pbar{{width:100%;height:16px;background:rgba(128,128,128,0.25);border-radius:999px;overflow:hidden;}}.pfill{{height:100%;border-radius:999px;}}.ftr{{text-align:center;color:#fff;font-size:30px;font-weight:bold;text-shadow:0 2px 10px rgba(0,0,0,0.6);}}</style></head><body><div class="bg"></div><div class="shade"></div><div class="shell"><div class="hdr"><div class="npill">{niche.upper()}</div><h1>{title}</h1></div>{center_html}<div class="ftr">Save this checklist &bull; Follow for daily guides</div></div></body></html>'
async def render_video(niche, title, voice, accent, soft_bg, card_bg, txt_col, bg_url, data):
    steps = data.get("steps", list())[:7]
    clips = list()
    segments = [(-1, data.get("hook", title))] + [(i, f"Step {i+1}: {s.get('name', '')}. {s.get('spoken_line', '')}") for i, s in enumerate(steps)]
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1080, "height": 1920})
        for idx, (step_idx, spoken) in enumerate(segments):
            mp3, png, mp4 = f"seg_{idx}.mp3", f"seg_{idx}.png", f"seg_{idx}.mp4"
            await edge_tts.Communicate(spoken, voice, rate="+8%").save(mp3)
            dur = max(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mp3]).decode().strip()), 2.2)
            await page.set_content(build_html(niche, title, accent, soft_bg, card_bg, txt_col, bg_url, data, step_idx))
            await page.screenshot(path=png)
            zoom_expr = "min(zoom+0.0012,1.12)" if idx % 2 == 0 else "max(1.12-0.0012*on,1.0)"
            frames = int(dur * 30)
            subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", png, "-i", mp3, "-vf", f"scale=1200:-1,zoompan=z='{zoom_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", mp4], check=True)
            clips.append(mp4)
        await browser.close()
    with open("concat.txt", "w", encoding="utf-8") as f:
        for c in clips: f.write(f"file '{c}'{NL}")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt", "-c", "copy", "creative_sample.mp4"], check=True)
def send_telegram_video(filepath, caption):
    boundary = "----CreativeBoundary7MA4YWxkTrZu0gW"
    with open(filepath, "rb") as vf: vbytes = vf.read()
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{TG_CHAT_ID}\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"creative_sample.mp4\"\r\nContent-Type: video/mp4\r\n\r\n").encode("utf-8") + vbytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    req = urllib.request.Request(HTTPS + "api" + DOT + "telegram" + DOT + "org" + SLASH + "bot" + TG_TOKEN + SLASH + "sendVideo", data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as resp: return json.loads(resp.read().decode("utf-8"))
def main():
    niche, title, voice, accent, soft_bg, card_bg, txt_col, bg_url = NICHES[0]
    print("Generating creative sample:", niche, "-", title)
    data = generate_guide(niche, title)
    asyncio.run(render_video(niche, title, voice, accent, soft_bg, card_bg, txt_col, bg_url, data))
    send_telegram_video("creative_sample.mp4", f"Creative Editorial Sample ({niche}){NL}{title}{NL}With real skincare background, smooth motion, progress bar & synced narration!")
    print("Sent creative_sample.mp4 to Telegram!")
main()
