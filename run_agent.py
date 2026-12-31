import os, json, base64, asyncio, subprocess, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta
import edge_tts
from playwright.async_api import async_playwright
from agent_topics import DOT, SLASH, NL, HTTPS, TOPICS, build_html
IST = timezone(timedelta(hours=5, minutes=30))
NOW = datetime.now(IST)
TODAY, SLOT = NOW.strftime("%Y-%m-%d"), ("morning" if NOW.hour < 14 else "evening")
GEMINI_KEY, GROQ_KEY = os.environ.get("GEMINI_API_KEY", "").strip(), os.environ.get("GROQ_API_KEY", "").strip()
TG_TOKEN, TG_CHAT_ID = os.environ.get("TG_REELS_TOKEN", "").strip(), os.environ.get("TG_REELS_CHAT_ID", "").strip()
YT_ID, YT_SEC, YT_REF = os.environ.get("YT_CLIENT_ID", "").strip(), os.environ.get("YT_CLIENT_SECRET", "").strip(), os.environ.get("YT_REFRESH_TOKEN", "").strip()
FB_PAGE_ID, FB_TOKEN = os.environ.get("FB_PAGE_ID", "").strip(), os.environ.get("FB_PAGE_TOKEN", "").strip()
def first(seq): return next(iter(seq))
def load_state():
    if os.path.exists("agent_state.json"):
        try:
            with open("agent_state.json", "r", encoding="utf-8") as f: return json.load(f)
        except Exception: pass
    return {"uploads": list(), "scores": dict()}
def save_state(st):
    with open("agent_state.json", "w", encoding="utf-8") as f: json.dump(st, f, indent=2, ensure_ascii=False)
def http_json(url, payload=None, headers=None, form=False):
    hdrs = {"User-Agent": "TamilReelsBot/1.0"}
    data = None
    if payload is not None:
        hdrs["Content-Type"] = "application/x-www-form-urlencoded" if form else "application/json"
        data = (urllib.parse.urlencode(payload) if form else json.dumps(payload)).encode("utf-8")
    if headers: hdrs.update(headers)
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=hdrs), timeout=60) as resp: return json.loads(resp.read().decode("utf-8"))
def yt_access_token():
    return http_json(HTTPS + "oauth2" + DOT + "googleapis" + DOT + "com" + SLASH + "token", {"client_id": YT_ID, "client_secret": YT_SEC, "refresh_token": YT_REF, "grant_type": "refresh_token"}, form=True)["access_token"]
def analyze_platforms(yt_token, state):
    hdrs = {"Authorization": "Bearer " + yt_token}
    ch = http_json(HTTPS + "www" + DOT + "googleapis" + DOT + "com" + SLASH + "youtube" + SLASH + "v3" + SLASH + "channels?part=statistics&mine=true", headers=hdrs)
    stats = first(ch.get("items", [dict()])).get("statistics", dict())
    yt_subs, yt_views = int(stats.get("subscriberCount", 0)), int(stats.get("viewCount", 0))
    vids = [u["video_id"] for u in state.get("uploads", list())[-10:] if u.get("video_id")]
    latest_yt = "First upload today"
    if vids:
        vres = http_json(HTTPS + "www" + DOT + "googleapis" + DOT + "com" + SLASH + "youtube" + SLASH + "v3" + SLASH + "videos?part=statistics&id=" + ",".join(vids), headers=hdrs)
        vmap = {it["id"]: it.get("statistics", dict()) for it in vres.get("items", list())}
        for u in state.get("uploads", list()):
            st = vmap.get(u.get("video_id"))
            if st:
                vw, lk = int(st.get("viewCount", 0)), int(st.get("likeCount", 0))
                u["views"], u["likes"] = vw, lk
                state["scores"][u["niche"]] = max(state["scores"].get(u["niche"], 1), vw + (lk * 10) + 1)
        last_u = state["uploads"][-1]
        latest_yt = f"{last_u.get('views', 0)} views, {last_u.get('likes', 0)} likes ({last_u.get('niche', '')})"
    fb_followers, fb_latest = 0, "First FB Reel today"
    if FB_PAGE_ID and FB_TOKEN:
        try:
            pg = http_json(HTTPS + "graph" + DOT + "facebook" + DOT + "com" + SLASH + "v21.0" + SLASH + FB_PAGE_ID + "?fields=followers_count,fan_count&access_token=" + urllib.parse.quote(FB_TOKEN))
            fb_followers = int(pg.get("followers_count", pg.get("fan_count", 0)))
        except Exception as e: print("FB stats note:", e)
    return yt_subs, yt_views, latest_yt, fb_followers, fb_latest
def pick_best_topic(state):
    used = {u.get("topic_id") for u in state.get("uploads", list())}
    pool = [t for t in TOPICS if t[1] == SLOT and t[0] not in used] or [t for t in TOPICS if t[0] not in used] or [t for t in TOPICS if t[1] == SLOT] or TOPICS
    scores = state.get("scores", dict())
    chosen = max(pool, key=lambda t: scores.get(t[2], 1))
    return chosen, (f"Top score ({scores.get(chosen[2], 1)} pts) in {SLOT} slot" if scores else f"Fresh {SLOT} niche rotation")
def to_data_uri(url, fallback=""):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}), timeout=20) as resp:
            raw = resp.read()
            if len(raw) > 5000: return "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")
    except Exception: pass
    return fallback
def extract_json(text):
    clean = NL.join(ln for ln in text.strip().splitlines() if not ln.strip().startswith("```")).strip()
    s, e = clean.find("{"), clean.rfind("}")
    return json.loads(clean[s:e+1] if s != -1 and e != -1 else clean)
def call_ai(prompt):
    if GEMINI_KEY:
        for m in ["gemini-2.5-flash", "gemini-flash-latest", "gemini-2.0-flash"]:
            try:
                res = http_json(HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + m + ":generateContent?key=" + GEMINI_KEY, {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.5}})
                return extract_json(first(first(res["candidates"])["content"]["parts"])["text"])
            except Exception: pass
    if GROQ_KEY:
        for m in ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]:
            try:
                res = http_json(HTTPS + "api" + DOT + "groq" + DOT + "com" + SLASH + "openai" + DOT + "v1" + SLASH + "chat" + SLASH + "completions", {"model": m, "messages": [{"role": "user", "content": prompt}], "temperature": 0.5}, headers={"Authorization": "Bearer " + GROQ_KEY})
                return extract_json(first(res["choices"])["message"]["content"])
            except Exception: pass
    return None
def generate_script(niche, title, steps_raw):
    spec = ", ".join(f"Step {i+1}: title='{t}', tip='{tip}'" for i, (t, tip, u) in enumerate(steps_raw))
    draft = call_ai(f"Write crystal-clear spoken Tamil voiceover lines for a fast-paced 7-step Reel titled '{title}' ({niche}). Hook MUST be under 8 words. Each step MUST strictly match: {spec}. Return ONLY raw JSON with keys: hook, steps (list of 7 objects with short_title, action_tip, spoken_line), outro.")
    if draft and len(draft.get("steps", list())) >= 7:
        verified = call_ai(f"Verify Tamil spelling, pronunciation, and exact match to {spec}. Return ONLY corrected raw JSON: {json.dumps(draft, ensure_ascii=False)}")
        return verified if (verified and len(verified.get("steps", list())) >= 7) else draft
    return {"hook": f"{title}!", "steps": [{"short_title": t, "action_tip": tip, "spoken_line": f"படி {i+1}, {t}. {tip}."} for i, (t, tip, u) in enumerate(steps_raw)], "outro": "தினமும் இதுபோன்ற பயனுள்ள குறிப்புகளுக்கு சப்ஸ்கிரைப் செய்யுங்கள்."}
async def render_mp4(niche, title, accent, bg_src, step_items, data):
    steps, clips = data.get("steps", list())[:7], list()
    segments = [(-1, data.get("hook", title))] + [(i, s.get("spoken_line", "")) for i, s in enumerate(steps)] + [(7, data.get("outro", "சப்ஸ்கிரைப் செய்து சேமித்துக்கொள்ளுங்கள்."))]
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1080, "height": 1920})
        for idx, (mode_idx, spoken) in enumerate(segments):
            mp3, png, mp4 = f"s_{idx}.mp3", f"s_{idx}.png", f"s_{idx}.mp4"
            await edge_tts.Communicate(spoken, "ta-IN-PallaviNeural", rate="-3%", pitch="+2Hz").save(mp3)
            dur = max(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mp3]).decode().strip()), 2.2)
            await page.set_content(build_html(niche, title, accent, bg_src, step_items, data, mode_idx), wait_until="domcontentloaded")
            await page.wait_for_timeout(400)
            await page.screenshot(path=png)
            subprocess.run(["ffmpeg", "-y", "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}", "-i", png, "-i", mp3, "-af", f"apad=whole_dur={dur:.3f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-t", f"{dur:.3f}", mp4], check=True)
            clips.append(mp4)
        await browser.close()
    with open("concat.txt", "w", encoding="utf-8") as f:
        for c in clips: f.write(f"file '{c}'{NL}")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", "final_short.mp4"], check=True)
def upload_youtube_short(token, filepath, title, niche):
    meta = json.dumps({"snippet": {"title": f"{title} #Shorts #Tamil", "description": f"{title} | {niche} #Shorts #TamilHealth #TamilSkincare", "categoryId": "26"}, "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}).encode("utf-8")
    q = urllib.parse.urlencode({"uploadType": "resumable", "part": "snippet,status"})
    init_req = urllib.request.Request(HTTPS + "www" + DOT + "googleapis" + DOT + "com" + SLASH + "upload" + SLASH + "youtube" + SLASH + "v3" + SLASH + "videos?" + q, data=meta, headers={"Authorization": "Bearer " + token, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4"})
    with urllib.request.urlopen(init_req, timeout=45) as resp: up_url = resp.headers["Location"]
    with open(filepath, "rb") as vf: vbytes = vf.read()
    with urllib.request.urlopen(urllib.request.Request(up_url, data=vbytes, headers={"Content-Type": "video/mp4"}), timeout=120) as uresp: return json.loads(uresp.read().decode("utf-8"))["id"]
