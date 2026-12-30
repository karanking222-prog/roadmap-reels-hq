import os, json, asyncio, subprocess, urllib.request
import edge_tts
from playwright.async_api import async_playwright
from visual_templates import DOT, SLASH, NL, HTTPS, NICHES, build_html
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GROQ_KEY = os.environ.get("GROQ_API_KEY", "").strip()
TG_TOKEN = os.environ.get("TG_BOT_TOKEN", "").strip()
TG_CHAT_ID = os.environ.get("TG_CHAT_ID", "").strip()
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
async def render_video(niche, title, voice, accent, soft_bg, bg_url, data):
    steps = data.get("steps", list())[:7]
    clips = list()
    segments = [(-1, data.get("hook", title))] + [(i, s.get("spoken_line", "")) for i, s in enumerate(steps)]
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1080, "height": 1920})
        for idx, (step_idx, spoken) in enumerate(segments):
            mp3, png, mp4 = f"seg_{idx}.mp3", f"seg_{idx}.png", f"seg_{idx}.mp4"
            await edge_tts.Communicate(spoken, voice, rate="+8%").save(mp3)
            dur = max(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mp3]).decode().strip()), 2.0)
            await page.set_content(build_html(niche, title, accent, soft_bg, bg_url, data, step_idx))
            await page.screenshot(path=png)
            zoom_expr = "min(zoom+0.0014,1.14)" if idx % 2 == 0 else "max(1.14-0.0014*on,1.0)"
            frames = int(dur * 30)
            subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", png, "-i", mp3, "-vf", f"scale=1220:-1,zoompan=z='{zoom_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", mp4], check=True)
            clips.append(mp4)
        await browser.close()
    with open("concat.txt", "w", encoding="utf-8") as f:
        for c in clips: f.write(f"file '{c}'{NL}")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt", "-c", "copy", "visual_sample.mp4"], check=True)
def send_telegram_video(filepath, caption):
    boundary = "----VisualBoundary7MA4YWxkTrZu0gW"
    with open(filepath, "rb") as vf: vbytes = vf.read()
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{TG_CHAT_ID}\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"visual_sample.mp4\"\r\nContent-Type: video/mp4\r\n\r\n").encode("utf-8") + vbytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    req = urllib.request.Request(HTTPS + "api" + DOT + "telegram" + DOT + "org" + SLASH + "bot" + TG_TOKEN + SLASH + "sendVideo", data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as resp: return json.loads(resp.read().decode("utf-8"))
def main():
    niche, title, voice, accent, soft_bg, bg_url = NICHES[0]
    print("Generating visual-first sample:", niche, "-", title)
    data = generate_guide(niche, title)
    asyncio.run(render_video(niche, title, voice, accent, soft_bg, bg_url, data))
    send_telegram_video("visual_sample.mp4", f"Visual-First Sample ({niche}){NL}{title}{NL}Zero stacked boxes - big custom icons, real background photo, bold single-step focus & live subtitles!")
    print("Sent visual_sample.mp4 to Telegram!")
main()
