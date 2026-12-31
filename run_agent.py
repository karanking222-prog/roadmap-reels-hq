import os, json, time, asyncio, datetime, requests, edge_tts
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import AudioFileClip, ImageClip, concatenate_videoclips
from agent_topics import TOPICS, get_niche_for_slot, download_photo, render_step_frame, render_summary_frame
from platform_clients import get_yt_token, fetch_yt_metrics, upload_youtube_short, upload_facebook_reel, send_telegram_report

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH

GROQ_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
YT_ID = os.environ.get("YT_CLIENT_ID", "").strip()
YT_SEC = os.environ.get("YT_CLIENT_SECRET", "").strip()
YT_REF = os.environ.get("YT_REFRESH_TOKEN", "").strip()
FB_PAGE = os.environ.get("FB_PAGE_ID", "").strip()
FB_TOK = os.environ.get("FB_PAGE_TOKEN", "").strip()
TG_TOKEN = os.environ.get("TG_REELS_TOKEN", "").strip()
TG_CHAT_ID = os.environ.get("TG_REELS_CHAT_ID", "").strip()

STATE_FILE = "agent_state.json"

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"used_ids": list(), "niche_scores": dict(), "recent_videos": list(), "runs": 0}

def save_state(st):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2, ensure_ascii=False)

def call_groq(prompt):
    if not GROQ_KEY:
        return ""
    url = HTTPS + "api" + DOT + "groq" + DOT + "com" + SLASH + "openai" + SLASH + "v1" + SLASH + "chat" + SLASH + "completions"
    hdr = {"Authorization": "Bearer " + GROQ_KEY, "Content-Type": "application/json", "User-Agent": "TamilReelsBot/1.0"}
    body = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}], "temperature": 0.4}
    try:
        r = requests.post(url, headers=hdr, json=body, timeout=45)
        if r.status_code == 200:
            choices = r.json().get("choices", list())
            first = next(iter(choices), dict())
            return first.get("message", dict()).get("content", "").strip()
    except Exception as e:
        print("Groq err:", e)
    return ""

def call_gemini(prompt):
    if not GEMINI_KEY:
        return ""
    url = HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + "gemini-2.0-flash:generateContent?key=" + GEMINI_KEY
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    try:
        r = requests.post(url, json=body, timeout=45)
        if r.status_code == 200:
            cands = r.json().get("candidates", list())
            first = next(iter(cands), dict())
            parts = first.get("content", dict()).get("parts", list())
            p0 = next(iter(parts), dict())
            return p0.get("text", "").strip()
    except Exception as e:
        print("Gemini err:", e)
    return ""

def generate_tamil_script(topic):
    steps_txt = "\n".join(topic.get("steps", list()))
    p1 = (
        "You are a native Tamil health and wellness educator. Write a natural, conversational spoken Tamil voiceover script "
        "for a 40-second vertical Reel on: " + topic.get("ta_title", "") + " (" + topic.get("en_title", "") + ").\n"
        "Cover these 7 steps smoothly in everyday spoken Tamil (avoid stiff bookish Tamil, no English words, no emojis, no bullet symbols):\n"
        + steps_txt + "\n"
        "End with a warm call to action asking viewers to save this video and subscribe for daily Tamil tips. Output ONLY the Tamil paragraphs."
    )
    draft = call_groq(p1) or call_gemini(p1)
    if not draft:
        draft = topic.get("ta_title", "") + ". " + ". ".join(topic.get("steps", list())) + ". இந்த பயனுள்ள தகவலை சேமித்து வைத்துக்கொள்ளுங்கள், மேலும் தினசரி தமிழ் குறிப்புகளுக்கு சப்ஸ்கிரைப் செய்யுங்கள்."
    p2 = (
        "Review this spoken Tamil health script for Tamil grammar naturalness and basic health safety. "
        "Fix any awkward phrasing or unsafe medical claims while keeping it warm, natural, spoken Tamil with zero emojis or headings. "
        "Return ONLY the final clean Tamil script:\n\n" + draft
    )
    checked = call_gemini(p2) or call_groq(p2) or draft
    return checked.replace("*", "").replace("#", "").strip()

async def synth_voice(text, out_mp3):
    comm = edge_tts.Communicate(text, "ta-IN-PallaviNeural", rate="-3%", pitch="+2Hz")
    await comm.save(out_mp3)

def pick_topic(st):
    ist_now = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    slot = "morning" if ist_now.hour < 14 else "evening"
    niche = get_niche_for_slot(slot, st.get("niche_scores", dict()))
    used = set(st.get("used_ids", list()))
    pool = [t for t in TOPICS if t.get("niche") == niche and t.get("id") not in used]
    if not pool:
        pool = [t for t in TOPICS if t.get("id") not in used]
    if not pool:
        st["used_ids"] = list()
        pool = list(TOPICS)
    chosen = next(iter(pool))
    st.setdefault("used_ids", list()).append(chosen.get("id"))
    return chosen, slot

def build_video(topic, audio_path, out_mp4):
    audio = AudioFileClip(audio_path)
    total_dur = max(audio.duration + 0.6, 16.0)
    steps = topic.get("steps", list())
    n_steps = len(steps)
    sum_dur = 4.2
    step_dur = max((total_dur - sum_dur) / max(n_steps, 1), 1.8)
    clips = list()
    for idx, step_text in enumerate(steps):
        img_file = "step_" + str(idx) + ".jpg"
        frame_file = "frame_" + str(idx) + ".png"
        photo_url = topic.get("photos", list())[idx] if idx < len(topic.get("photos", list())) else ""
        download_photo(photo_url, img_file)
        render_step_frame(img_file, topic.get("ta_title", ""), idx + 1, n_steps, step_text, frame_file)
        c = ImageClip(frame_file).set_duration(step_dur)
        clips.append(c)
    sum_file = "summary_frame.png"
    render_summary_frame(topic.get("ta_title", ""), steps, sum_file)
    clips.append(ImageClip(sum_file).set_duration(sum_dur))
    video = concatenate_videoclips(clips, method="compose").set_audio(audio)
    video.write_videofile(out_mp4, fps=24, codec="libx264", audio_codec="aac", preset="ultrafast", threads=2, logger=None)

def build_report(st, topic, slot, yt_id, fb_id, metrics):
    subs = metrics.get("subs", 0)
    views = metrics.get("views", 0)
    likes = metrics.get("likes", 0)
    t1_sub_rem = max(500 - subs, 0)
    t1_view_rem = max(3000000 - views, 0)
    t2_sub_rem = max(1000 - subs, 0)
    t2_view_rem = max(10000000 - views, 0)
    lines = [
        "Tamil Reels Autopilot Report (" + slot.upper() + ")",
        "Topic: " + topic.get("ta_title", "") + " (" + topic.get("niche", "") + ")",
        "YouTube ID: " + str(yt_id),
        "Facebook ID: " + str(fb_id),
        "",
        "Channel Totals -> Subs: " + str(subs) + " | 90d Views: " + str(views) + " | Likes: " + str(likes),
        "YT Tier 1 (500 Subs / 3M Views) Left: " + str(t1_sub_rem) + " subs, " + str(t1_view_rem) + " views",
        "YT Tier 2 (1K Subs / 10M Views) Left: " + str(t2_sub_rem) + " subs, " + str(t2_view_rem) + " views",
        "FB Reels Monetization: Active once Page crosses consistent original Reels plays & policy review."
    ]
    return "\n".join(lines)

def main():
    st = load_state()
    yt_tok = get_yt_token(YT_ID, YT_SEC, YT_REF)
    metrics = fetch_yt_metrics(yt_tok, st)
    topic, slot = pick_topic(st)
    print("Selected:", topic.get("id"), "Slot:", slot)
    script = generate_tamil_script(topic)
    asyncio.run(synth_voice(script, "voice.mp3"))
    build_video(topic, "voice.mp3", "final_short.mp4")
    title = topic.get("ta_title", "") + " #Shorts #TamilHealth #TamilTips"
    desc = topic.get("ta_title", "") + "\n\n" + "\n".join(topic.get("steps", list())) + "\n\n#TamilShorts #TamilReels #HealthyTamil"
    yt_id = upload_youtube_short(yt_tok, "final_short.mp4", title, desc)
    fb_id = upload_facebook_reel(FB_PAGE, FB_TOK, "final_short.mp4", desc)
    if yt_id:
        st.setdefault("recent_videos", list()).append({"video_id": yt_id, "niche": topic.get("niche", "")})
        st["recent_videos"] = st["recent_videos"][-20:]
    st["runs"] = st.get("runs", 0) + 1
    save_state(st)
    report = build_report(st, topic, slot, yt_id, fb_id, metrics)
    send_telegram_report(TG_TOKEN, TG_CHAT_ID, "final_short.mp4", report)
    print("Done! YT:", yt_id, "FB:", fb_id)
main()
