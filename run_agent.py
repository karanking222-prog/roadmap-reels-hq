import os, json, asyncio, datetime, requests, edge_tts
from PIL import Image
if not hasattr(Image, "ANTIALIAS"):
    Image.ANTIALIAS = Image.LANCZOS

from moviepy.editor import AudioFileClip, ImageClip, CompositeVideoClip, concatenate_videoclips, concatenate_audioclips
from agent_topics import TOPICS, get_niche_for_slot, download_photo, make_zoom_bg, render_step_overlay, render_summary_frame
from platform_clients import get_yt_token, fetch_yt_metrics, upload_youtube_short, upload_facebook_reel, send_telegram_report
from qa_agents import agent_image_voice_check, agent_scene_topic_check, agent_final_master_check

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
PREVIEW_ONLY = os.environ.get("PREVIEW_ONLY", "false").strip().lower() == "true"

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
    body = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}], "temperature": 0.3}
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

def build_spoken_segments(topic):
    vlines = topic.get("voice_lines", list())
    raw_lines = [topic.get("ta_title", "")] + list(vlines) + ["இந்த குறிப்புகளை சேமித்து நண்பர்களுடன் பகிர்ந்து கொள்ளுங்கள்."]
    joined = "\n".join(raw_lines)
    p = (
        "Polish these 9 short Tamil voiceover lines so they sound warm, natural, and conversational when spoken aloud. "
        "Keep EXACTLY 9 lines in the exact same order. Do not add numbers, English words, emojis, or markdown:\n\n" + joined
    )
    out = call_groq(p) or call_gemini(p) or joined
    lines = [ln.replace("*", "").replace("#", "").strip() for ln in out.splitlines() if ln.strip()]
    if len(lines) != 9:
        return raw_lines
    return lines

async def synth_segments(lines):
    files = list()
    for i, txt in enumerate(lines):
        fn = "seg_" + str(i) + ".mp3"
        comm = edge_tts.Communicate(txt, "ta-IN-PallaviNeural", rate="+10%", pitch="+2Hz")
        await comm.save(fn)
        files.append(fn)
    return files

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
    if not PREVIEW_ONLY:
        st.setdefault("used_ids", list()).append(chosen.get("id"))
    return chosen, slot

def build_synced_video(topic, img_files, seg_files, out_mp4):
    labels = topic.get("labels", list())
    n_steps = len(labels)
    clips = list()
    auds = [AudioFileClip(fn) for fn in seg_files]
    expected_dur = 0.0
    for idx, lbl in enumerate(labels):
        bg_file = "bg_" + str(idx) + ".jpg"
        ov_file = "ov_" + str(idx) + ".png"
        make_zoom_bg(img_files[idx], 1.08).save(bg_file, quality=92)
        render_step_overlay(topic.get("ta_title", ""), idx + 1, n_steps, lbl, ov_file)
        seg_aud = concatenate_audioclips([auds[0], auds[1]]) if idx == 0 else auds[idx + 1]
        dur = seg_aud.duration + 0.12
        expected_dur += dur
        bg_clip = ImageClip(bg_file).set_duration(dur).resize(lambda t, d=dur: 1.0 + 0.05 * (t / max(d, 0.1)))
        ov_clip = ImageClip(ov_file).set_duration(dur)
        comp = CompositeVideoClip([bg_clip.set_position("center"), ov_clip], size=(1080, 1920)).set_audio(seg_aud)
        clips.append(comp)
    sum_file = "summary_frame.png"
    render_summary_frame(topic.get("ta_title", ""), labels, sum_file)
    cta_aud = auds[8]
    sum_dur = max(cta_aud.duration + 0.6, 3.2)
    expected_dur += sum_dur
    clips.append(ImageClip(sum_file).set_duration(sum_dur).set_audio(cta_aud))
    video = concatenate_videoclips(clips, method="compose")
    video.write_videofile(out_mp4, fps=24, codec="libx264", audio_codec="aac", preset="ultrafast", threads=2, logger=None)
    return expected_dur

def main():
    st = load_state()
    yt_tok = "" if PREVIEW_ONLY else get_yt_token(YT_ID, YT_SEC, YT_REF)
    metrics = {"subs": 0, "views": 0, "likes": 0} if PREVIEW_ONLY else fetch_yt_metrics(yt_tok, st)
    topic, slot = pick_topic(st)
    labels = topic.get("labels", list())
    lines = build_spoken_segments(topic)
    seg_files = asyncio.run(synth_segments(lines))
    img_files = list()
    for idx in range(len(labels)):
        fn = "step_" + str(idx) + ".jpg"
        purl = topic.get("photos", list())[idx] if idx < len(topic.get("photos", list())) else ""
        download_photo(purl, fn)
        img_files.append(fn)

    ok1, msg1 = agent_image_voice_check(img_files, seg_files, labels, GEMINI_KEY)
    ok2, msg2 = agent_scene_topic_check(topic, lines, GROQ_KEY, GEMINI_KEY)
    if not (ok1 and ok2):
        err_report = "QA BLOCKED (Pre-Render)\nAgent 1 (Img/Voice): " + msg1 + "\nAgent 2 (Scene/Topic): " + msg2
        send_telegram_report(TG_TOKEN, TG_CHAT_ID, "", err_report)
        raise RuntimeError(err_report)

    expected_dur = build_synced_video(topic, img_files, seg_files, "final_short.mp4")
    ok3, msg3 = agent_final_master_check("final_short.mp4", expected_dur)
    if not ok3:
        err_report = "QA BLOCKED (Final Video)\nAgent 3 (Master Check): " + msg3
        send_telegram_report(TG_TOKEN, TG_CHAT_ID, "final_short.mp4", err_report)
        raise RuntimeError(err_report)

    if PREVIEW_ONLY:
        yt_id, fb_id = "PREVIEW", "PREVIEW"
        report = "3-AGENT QA PASSED (PREVIEW ONLY)\nTopic: " + topic.get("ta_title", "") + "\n1. " + msg1 + "\n2. " + msg2 + "\n3. " + msg3
    else:
        title = topic.get("ta_title", "") + " #Shorts #TamilHealth #TamilTips"
        desc = topic.get("ta_title", "") + "\n\n" + "\n".join(labels) + "\n\n#TamilShorts #TamilReels #HealthyTamil"
        yt_id = upload_youtube_short(yt_tok, "final_short.mp4", title, desc)
        fb_id = upload_facebook_reel(FB_PAGE, FB_TOK, "final_short.mp4", desc)
        if yt_id:
            st.setdefault("recent_videos", list()).append({"video_id": yt_id, "niche": topic.get("niche", "")})
            st["recent_videos"] = st["recent_videos"][-20:]
        st["runs"] = st.get("runs", 0) + 1
        save_state(st)
        subs, views, likes = metrics.get("subs", 0), metrics.get("views", 0), metrics.get("likes", 0)
        report = (
            "3-AGENT QA PASSED & PUBLISHED (" + slot.upper() + ")\n"
            "Topic: " + topic.get("ta_title", "") + "\n"
            "YT ID: " + str(yt_id) + " | FB ID: " + str(fb_id) + "\n"
            "Subs: " + str(subs) + " | 90d Views: " + str(views) + " | Likes: " + str(likes) + "\n"
            "Tier 1 Left: " + str(max(500 - subs, 0)) + " subs, " + str(max(3000000 - views, 0)) + " views"
        )
    send_telegram_report(TG_TOKEN, TG_CHAT_ID, "final_short.mp4", report)
    print("Done! YT:", yt_id, "FB:", fb_id)
main()
