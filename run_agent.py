import os, json, asyncio, datetime, subprocess, requests, edge_tts
from PIL import Image
from moviepy.editor import AudioFileClip, ImageClip, VideoFileClip, concatenate_videoclips
from agent_topics import TOPICS
from agent_visuals import fetch_verified_photo
from niche_renderers import render_hook_cover, render_editorial_card, render_niche_summary
from platform_clients import get_yt_token, fetch_yt_metrics, upload_youtube_short, upload_facebook_reel, send_telegram_report
from qa_agents import agent_final_master_check
from analytics_agent import infer_subtheme, update_performance_scores, build_daily_telegram_report
from fact_and_dedup_agent import is_duplicate_topic, register_published_topic, fact_check_topic, generate_fresh_women_topic

GROQ_KEY = os.environ.get("GROQ_API_KEY", "").strip()
PIXABAY_KEY = os.environ.get("PIXABAY_API_KEY", "").strip()
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
YT_ID = os.environ.get("YT_CLIENT_ID", "").strip()
YT_SEC = os.environ.get("YT_CLIENT_SECRET", "").strip()
YT_REF = os.environ.get("YT_REFRESH_TOKEN", "").strip()
FB_PAGE = os.environ.get("FB_PAGE_ID", "").strip()
FB_TOK = os.environ.get("FB_PAGE_TOKEN", "").strip()
TG_TOKEN = os.environ.get("TG_REELS_TOKEN", "").strip()
TG_CHAT_ID = os.environ.get("TG_REELS_CHAT_ID", "").strip()
PREVIEW_MODE = os.environ.get("PREVIEW_MODE", "live").strip().lower()

STATE_FILE = "agent_state.json"

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"used_ids": list(), "title_hashes": list(), "subtheme_scores": dict(), "recent_videos": list(), "post_history": list(), "runs": 0, "morning_count": 0, "evening_count": 0}

def save_state(st):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2, ensure_ascii=False)

async def synth_segments(lines, voice, prefix):
    files = list()
    for i, txt in enumerate(lines):
        fn = prefix + "_seg_" + str(i) + ".mp3"
        comm = edge_tts.Communicate(txt, voice, rate="+2%", pitch="-5Hz")
        await comm.save(fn)
        files.append(fn)
    return files

def make_smooth_motion_clip(img_png, aud_clip, temp_mp4):
    dur = aud_clip.duration + 0.12
    frames = max(int(dur * 24), 24)
    vf = "scale=2160:3840,zoompan=z='min(zoom+0.0008,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=" + str(frames) + ":s=1080x1920:fps=24"
    cmd = ["ffmpeg", "-y", "-loop", "1", "-i", img_png, "-vf", vf, "-t", str(round(dur, 3)), "-c:v", "libx264", "-pix_fmt", "yuv420p", temp_mp4]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    return VideoFileClip(temp_mp4).set_audio(aud_clip), dur

def build_magazine_video(topic, seg_files, out_mp4):
    tid = topic.get("id", "vid")
    title = topic.get("ta_title", "")
    sub = topic.get("subtitle", "இன்றே முயற்சி செய்து பாருங்கள்!")
    labels = topic.get("labels", list())
    vlines = topic.get("voice_lines", list())
    queries = topic.get("queries", list())
    backups = topic.get("backups", list())
    musts = topic.get("must_show", list())
    n_steps = len(labels)
    auds = [AudioFileClip(fn) for fn in seg_files]
    it_a = iter(auds)
    a_title = next(it_a)
    step_auds = [next(it_a) for _ in range(n_steps)]
    a_cta = next(it_a)
    clips = list()
    expected_dur = 0.0

    cover_png = tid + "_cover.png"
    render_hook_cover(title, sub, cover_png)
    cdur = max(a_title.duration + 0.15, 2.2)
    expected_dur += cdur
    clips.append(ImageClip(cover_png).set_duration(cdur).set_audio(a_title))

    for idx, lbl in enumerate(labels):
        raw_jpg = tid + "_raw_" + str(idx) + ".jpg"
        card_png = tid + "_card_" + str(idx) + ".png"
        step_mp4 = tid + "_step_" + str(idx) + ".mp4"
        q = queries[idx] if idx < len(queries) else lbl
        bq = backups[idx] if idx < len(backups) else q
        ms = musts[idx] if idx < len(musts) else q
        if not fetch_verified_photo(q, bq, ms, raw_jpg, PIXABAY_KEY, GEMINI_KEY):
            raise RuntimeError("Visual QA rejected step " + str(idx + 1) + ": " + ms)
        render_editorial_card(raw_jpg, title, idx + 1, n_steps, lbl, vlines[idx], card_png)
        vclip, dur = make_smooth_motion_clip(card_png, step_auds[idx], step_mp4)
        expected_dur += dur
        clips.append(vclip)

    sum_png = tid + "_summary.png"
    render_niche_summary("women_hacks", "ta", title, labels, sum_png)
    sdur = max(a_cta.duration + 0.6, 3.0)
    expected_dur += sdur
    clips.append(ImageClip(sum_png).set_duration(sdur).set_audio(a_cta))

    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(out_mp4, fps=24, codec="libx264", audio_codec="aac", preset="ultrafast", threads=2, logger=None)
    return expected_dur

def select_unique_topic(st, best_sub):
    avail = [t for t in TOPICS if not is_duplicate_topic(t, st)]
    if avail:
        scores = st.get("subtheme_scores", dict())
        avail.sort(key=lambda t: scores.get(infer_subtheme(t.get("id", "")), 0.0), reverse=True)
        return next(iter(avail))
    fresh = generate_fresh_women_topic(st, best_sub, GEMINI_KEY, GROQ_KEY)
    if fresh and not is_duplicate_topic(fresh, st):
        return fresh
    return None

def process_topic(topic, slot, is_live, yt_tok, st, metrics, best_sub, top_vid, insight):
    if is_live and is_duplicate_topic(topic, st):
        send_telegram_report(TG_TOKEN, TG_CHAT_ID, "", "DUPLICATE BLOCKED: Already posted -> " + topic.get("ta_title", ""))
        return
    fact_ok, fact_msg = fact_check_topic(topic, GEMINI_KEY, GROQ_KEY)
    if not fact_ok:
        send_telegram_report(TG_TOKEN, TG_CHAT_ID, "", "FACT-CHECK BLOCKED (" + topic.get("id", "") + "): " + fact_msg)
        return
    tid = topic.get("id", "vid")
    voice = topic.get("voice", "ta-IN-ValluvarNeural")
    cta = "இந்த பயனுள்ள ரகசியங்களை சேமித்து வைத்து, உங்கள் தோழிகளுடன் பகிர்ந்து கொள்ளுங்கள்!"
    lines = [topic.get("ta_title", "")] + list(topic.get("voice_lines", list())) + [cta]
    seg_files = asyncio.run(synth_segments(lines, voice, tid))
    out_mp4 = tid + "_final.mp4"
    try:
        expected_dur = build_magazine_video(topic, seg_files, out_mp4)
    except Exception as e:
        send_telegram_report(TG_TOKEN, TG_CHAT_ID, "", "VISUAL QA BLOCKED (" + tid + "): " + str(e))
        return
    ok, msg = agent_final_master_check(out_mp4, expected_dur)
    if not ok:
        send_telegram_report(TG_TOKEN, TG_CHAT_ID, out_mp4, "MASTER QA BLOCKED: " + msg)
        return
    if not is_live:
        rep = build_daily_telegram_report(st, topic, slot, "PREVIEW", "PREVIEW", metrics, best_sub, top_vid, insight, fact_msg, False)
        send_telegram_report(TG_TOKEN, TG_CHAT_ID, out_mp4, rep)
        return
    tags = "#Shorts #TamilTips #TamilWomen #TamilReels"
    title = topic.get("ta_title", "") + " " + tags
    desc = topic.get("ta_title", "") + "\n\n" + "\n".join(topic.get("labels", list())) + "\n\n" + tags
    yt_id = upload_youtube_short(yt_tok, out_mp4, title, desc)
    fb_id = upload_facebook_reel(FB_PAGE, FB_TOK, out_mp4, desc)
    if yt_id:
        st.setdefault("recent_videos", list()).append({"video_id": yt_id, "subtheme": infer_subtheme(tid)})
        st["recent_videos"] = st["recent_videos"][-25:]
    register_published_topic(topic, slot, yt_id, fb_id, st)
    save_state(st)
    rep = build_daily_telegram_report(st, topic, slot, yt_id, fb_id, metrics, best_sub, top_vid, insight, fact_msg, True)
    send_telegram_report(TG_TOKEN, TG_CHAT_ID, out_mp4, rep)

def main():
    st = load_state()
    ist_now = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    slot = "morning" if ist_now.hour < 14 else "evening"
    is_live = PREVIEW_MODE == "live"
    yt_tok = get_yt_token(YT_ID, YT_SEC, YT_REF)
    metrics = fetch_yt_metrics(yt_tok, st) if yt_tok else dict()
    best_sub, top_vid, insight = update_performance_scores(yt_tok, st, GEMINI_KEY)
    if PREVIEW_MODE == "preview_all":
        for t in TOPICS[:3]:
            process_topic(t, slot, False, yt_tok, st, metrics, best_sub, top_vid, insight)
        return
    chosen = select_unique_topic(st, best_sub)
    if not chosen:
        send_telegram_report(TG_TOKEN, TG_CHAT_ID, "", "NO NEW UNIQUE TOPIC AVAILABLE — All topics verified posted, zero duplicates sent.")
        return
    process_topic(chosen, slot, is_live, yt_tok, st, metrics, best_sub, top_vid, insight)
main()
