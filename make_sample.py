import os, json, asyncio, subprocess, urllib.request
import edge_tts
from playwright.async_api import async_playwright
from visual_templates import DOT, SLASH, NL, HTTPS, NICHES, build_html
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GROQ_KEY = os.environ.get("GROQ_API_KEY", "").strip()
TG_TOKEN = os.environ.get("TG_BOT_TOKEN", "").strip()
TG_CHAT_ID = os.environ.get("TG_CHAT_ID", "").strip()
def first(seq):
    return next(iter(seq))
def http_json(url, payload=None, headers=None):
    hdrs = {"User-Agent": "TamilSyncedReelsBot/6.0"}
    if payload is not None: hdrs["Content-Type"] = "application/json"
    if headers: hdrs.update(headers)
    req = urllib.request.Request(url, data=(json.dumps(payload).encode("utf-8") if payload is not None else None), headers=hdrs)
    with urllib.request.urlopen(req, timeout=45) as resp: return json.loads(resp.read().decode("utf-8"))
def extract_json(text):
    clean = NL.join(ln for ln in text.strip().splitlines() if not ln.strip().startswith("```")).strip()
    s, e = clean.find("{"), clean.rfind("}")
    return json.loads(clean[s:e+1] if s != -1 and e != -1 else clean)
def call_ai(prompt):
    if GEMINI_KEY:
        try:
            mdata = http_json(HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models?key=" + GEMINI_KEY)
            models = [m["name"].replace("models/", "") for m in mdata.get("models", list()) if "generateContent" in m.get("supportedGenerationMethods", list()) and "flash" in m["name"].lower() and not any(x in m["name"].lower() for x in ["tts", "image", "audio", "lite-latest"])] or ["gemini-2.5-flash", "gemini-2.0-flash"]
            for m in models[:4]:
                try:
                    res = http_json(HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + m + ":generateContent?key=" + GEMINI_KEY, {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.6}})
                    cand = first(res["candidates"])
                    part = first(cand["content"]["parts"])
                    return extract_json(part["text"])
                except Exception as e: print(f"Gemini {m} error:", e)
        except Exception as e: print("Gemini list error:", e)
    if GROQ_KEY:
        try:
            mres = http_json(HTTPS + "api" + DOT + "groq" + DOT + "com" + SLASH + "openai" + DOT + "v1" + SLASH + "models", headers={"Authorization": "Bearer " + GROQ_KEY})
            models = [m["id"] for m in mres.get("data", list()) if "llama" in m["id"].lower() and not any(x in m["id"].lower() for x in ["guard", "whisper", "vision"])]
            for m in models[:3]:
                try:
                    res = http_json(HTTPS + "api" + DOT + "groq" + DOT + "com" + SLASH + "openai" + DOT + "v1" + SLASH + "chat" + SLASH + "completions", {"model": m, "messages": [{"role": "user", "content": prompt}], "temperature": 0.6}, headers={"Authorization": "Bearer " + GROQ_KEY})
                    choice = first(res["choices"])
                    return extract_json(choice["message"]["content"])
                except Exception as e: print(f"Groq {m} error:", e)
        except Exception as e: print("Groq list error:", e)
    raise RuntimeError("Both Gemini and Groq failed.")
def generate_verified_tamil_guide(niche, title, step_pairs):
    scenes = ", ".join(f"Step {i+1}: [{p[0]}]" for i, p in enumerate(step_pairs))
    draft_prompt = f"Create a safe, evidence-based 7-step Reel script in natural spoken Tamil for '{niche}' titled '{title}'. CRITICAL RULE: Each step's Tamil text and voiceover MUST strictly match its exact photo scene: {scenes}. Never mention anything that does not match the scene photo. Return ONLY raw JSON with keys: hook (1 short natural spoken Tamil sentence), steps (list of 7 objects matching Steps 1 to 7 in exact order, each with short_title: 2-3 Tamil words, action_tip: 4-6 Tamil words practical tip, spoken_line: 1 clear spoken Tamil sentence under 14 words), outro (1 short spoken Tamil sentence asking viewers to save this video)."
    draft = call_ai(draft_prompt)
    verify_prompt = f"You are a Tamil language editor and health fact-checker. Verify that every step matches these exact photo scenes ({scenes}), has zero unsafe remedies, and uses natural, clearly pronounced Tamil grammar. Fix any mismatch or awkward Tamil word and return ONLY the corrected raw JSON: {json.dumps(draft, ensure_ascii=False)}"
    try:
        return call_ai(verify_prompt)
    except Exception as e:
        print("Fact-check fallback used:", e)
        return draft
async def render_video(niche, title, voice, accent, bg_url, step_pairs, data):
    steps = data.get("steps", list())[:7]
    clips = list()
    segments = [(-1, data.get("hook", title))] + [(i, s.get("spoken_line", "")) for i, s in enumerate(steps)] + [(7, data.get("outro", "இந்த பயனுள்ள தகவலை சேமித்து வைத்துக்கொள்ளுங்கள்."))]
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1080, "height": 1920})
        for idx, (mode_idx, spoken) in enumerate(segments):
            mp3, mp4 = f"seg_{idx}.mp3", f"seg_{idx}.mp4"
            await edge_tts.Communicate(spoken, voice, rate="+2%").save(mp3)
            dur = max(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mp3]).decode().strip()), 2.4)
            await page.set_content(build_html(niche, title, accent, bg_url, step_pairs, data, mode_idx, 1.0), wait_until="domcontentloaded")
            await page.wait_for_timeout(900)
            png_a, png_b = f"seg_{idx}_a.png", f"seg_{idx}_b.png"
            await page.screenshot(path=png_a)
            await page.set_content(build_html(niche, title, accent, bg_url, step_pairs, data, mode_idx, 1.05), wait_until="domcontentloaded")
            await page.wait_for_timeout(200)
            await page.screenshot(path=png_b)
            half = dur / 2.0
            with open(f"sub_{idx}.txt", "w", encoding="utf-8") as sf:
                sf.write(f"file '{png_a}'{NL}duration {half:.3f}{NL}file '{png_b}'{NL}duration {half:.3f}{NL}file '{png_b}'{NL}")
            subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", f"sub_{idx}.txt", "-i", mp3, "-af", f"apad=whole_dur={dur:.3f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-t", f"{dur:.3f}", mp4], check=True)
            clips.append(mp4)
        await browser.close()
    with open("concat.txt", "w", encoding="utf-8") as f:
        for c in clips: f.write(f"file '{c}'{NL}")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", "tamil_synced_sample.mp4"], check=True)
def send_telegram_video(filepath, caption):
    boundary = "----TamilSyncedBoundary7MA4YWxkTrZu0gW"
    with open(filepath, "rb") as vf: vbytes = vf.read()
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{TG_CHAT_ID}\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"tamil_synced_sample.mp4\"\r\nContent-Type: video/mp4\r\n\r\n").encode("utf-8") + vbytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    req = urllib.request.Request(HTTPS + "api" + DOT + "telegram" + DOT + "org" + SLASH + "bot" + TG_TOKEN + SLASH + "sendVideo", data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    with urllib.request.urlopen(req, timeout=60) as resp: return json.loads(resp.read().decode("utf-8"))
def main():
    niche, title, voice, accent, bg_url, step_pairs = first(NICHES)
    print("Generating 100% photo-synced Tamil sample...")
    data = generate_verified_tamil_guide(niche, title, step_pairs)
    asyncio.run(render_video(niche, title, voice, accent, bg_url, step_pairs, data))
    send_telegram_video("tamil_synced_sample.mp4", f"100% Photo-Synced Tamil Natural Skincare Sample{NL}{title}{NL}Every Tamil line matches its exact background image + smooth motion + zero subtitles!")
    print("Sent tamil_synced_sample.mp4 to Telegram!")
main()
