import os, json, asyncio, datetime, requests, edge_tts
from PIL import Image
if not hasattr(Image, "ANTIALIAS"):
    Image.ANTIALIAS = Image.LANCZOS

from moviepy.editor import AudioFileClip, ImageClip, VideoFileClip, CompositeVideoClip, concatenate_videoclips, concatenate_audioclips
from agent_topics import TOPICS, get_niche_for_slot
from agent_visuals import get_step_visual
from niche_renderers import render_niche_overlay, render_niche_summary
from platform_clients import get_yt_token, fetch_yt_metrics, upload_youtube_short, upload_facebook_reel, send_telegram_report
from qa_agents import agent_final_master_check

PIXABAY_KEY = os.environ.get("PIXABAY_API_KEY", "").strip()
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
YT_ID = os.environ.get("YT_CLIENT_ID", "").strip()
YT_SEC = os.environ.get("YT_CLIENT_SECRET", "").strip()
YT_REF = os.environ.get("YT_REFRESH_TOKEN", "").strip()
FB_PAGE = os.environ.get("FB_PAGE_ID", "").strip()
FB_TOK = os.environ.get("FB_PAGE_TOKEN", "").strip()
TG_TOKEN = os.environ.get("TG_REELS_TOKEN", "").strip()
TG_CHAT_ID = os.environ.get("TG_REELS_CHAT_ID", "").strip()
PREVIEW_MODE = os.environ.get("PREVIEW_MODE", "fitness").strip().lower()

STATE_FILE = "agent_state.json"

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"used_ids": list(), "niche_scores": dict(), "recent_videos": list(), "runs": 0}

def save_state(st):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2, ensure_ascii=False)

async def synth_segments(lines, voice, prefix):
    files = list()
    for i, txt in enumerate(lines):
        fn = prefix + "_seg_" + str(i) + ".mp3"
        comm = edge_tts.Communicate(txt, voice, rate="+8%", pitch="+1Hz")
        await comm.save(fn)
        files.append(fn)
    return files

def fit_clip_1080x1920(vclip, dur):
    if vclip.duration < dur:
        loops = int(dur // max(vclip.duration, 0.2)) + 1
        vclip = concatenate_videoclips([vclip] * loops)
    vclip = vclip.subclip(0, dur).without_audio()
    w, h = vclip.size
    scale = max(1080 / w, 1920 / h)
    nw, nh = int(w * scale) + 2, int(h * scale) + 2
    vclip = vclip.resize((nw, nh))
    x1, y1 = (nw - 1080) // 2, (nh - 1920) // 2
    return vclip.crop(x1=x1, y1=y1, x2=x1 + 1080, y2=y1 + 1920)

def fit_img_1080x1920(img_path, out_jpg):
    im = Image.open(img_path).convert("RGB")
    s = max(1080 / im.width, 1920 / im.height)
    nw, nh = int(im.width * s), int(im.height * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    l, t = (nw - 1080) // 2, (nh - 1920) // 2
    im.crop((l, t, l + 1080, t + 1920)).save(out_jpg, quality=94)

def build_niche_video(topic, seg_files, out_mp4):
    tid = topic.get("id", "vid")
    niche = topic.get("niche", "health")
    lang = topic.get("lang", "ta")
    title = topic.get("ta_title", "")
    labels = topic.get("labels", list())
    modes = topic.get("visual_modes", list())
    queries = topic.get("queries", list())
    prompts = topic.get("ai_prompts", list())
    n_steps = len(labels)
    auds = [AudioFileClip(fn) for fn in seg_files]
    it_a = iter(auds)
    a_title = next(it_a)
    step_auds = [next(it_a) for _ in range(n_steps)]
    a_cta = next(it_a)
    clips = list()
    expected_dur = 0.0
    for idx, lbl in enumerate(labels):
        mode = modes[idx] if idx < len(modes) else "image"
        q = queries[idx] if idx < len(queries) else lbl
        ap = prompts[idx] if idx < len(prompts) else q
        vtype, vpath, _ = get_step_visual(mode, q, ap, tid, idx, PIXABAY_KEY, GEMINI_KEY)
        ov_png = tid + "_ov_" + str(idx) + ".png"
        render_niche_overlay(niche, lang, title, idx + 1, n_steps, lbl, ov_png)
        cur_a = step_auds[idx]
        seg_a = concatenate_audioclips([a_title, cur_a]) if idx == 0 else cur_a
        dur = seg_a.duration + 0.12
        expected_dur += dur
        if vtype == "video":
            base = fit_clip_1080x1920(VideoFileClip(vpath), dur)
        else:
            bg_jpg = tid + "_bg_" + str(idx) + ".jpg"
            fit_img_1080x1920(vpath, bg_jpg)
            base = ImageClip(bg_jpg).set_duration(dur)
        ov_clip = ImageClip(ov_png).set_duration(dur)
        comp = CompositeVideoClip([base, ov_clip], size=(1080, 1920)).set_audio(seg_a)
        clips.append(comp)
    sum_png = tid + "_summary.png"
    render_niche_summary(niche, lang, title, labels, sum_png)
    sum_dur = max(a_cta.duration + 0.6, 3.2)
    expected_dur += sum_dur
    clips.append(ImageClip(sum_png).set_duration(sum_dur).set_audio(a_cta))
    final = concatenate_videoclips(clips, method="compose")
    final.write_videofile(out_mp4, fps=24, codec="libx264", audio_codec="aac", preset="ultrafast", threads=2, logger=None)
    return expected_dur

def process_topic(topic, slot, is_live, yt_tok, st, metrics):
    tid = topic.get("id", "vid")
    lang = topic.get("lang", "ta")
    voice = topic.get("voice", "ta-IN-PallaviNeural")
    cta = "Save and share this video, and follow for daily tips." if lang == "en" else "இந்த குறிப்புகளை சேமித்து நண்பர்களுடன் பகிர்ந்து கொள்ளுங்கள்."
    lines = [topic.get("ta_title", "")] + list(topic.get("voice_lines", list())) + [cta]
    seg_files = asyncio.run(synth_segments(lines, voice, tid))
    out_mp4 = tid + "_final.mp4"
    expected_dur = build_niche_video(topic, seg_files, out_mp4)
    ok, msg = agent_final_master_check(out_mp4, expected_dur)
    if not ok:
        send_telegram_report(TG_TOKEN, TG_CHAT_ID, out_mp4, "QA BLOCKED (" + tid + "): " + msg)
        return
    if not is_live:
        cap = "PREVIEW [" + topic.get("niche", "").upper() + " | " + lang.upper() + "]\n" + topic.get("ta_title", "") + "\n" + msg
        send_telegram_report(TG_TOKEN, TG_CHAT_ID, out_mp4, cap)
        return
    tags = "#Shorts #AITools #Productivity" if lang == "en" else "#Shorts #TamilHealth #TamilTips"
    title = topic.get("ta_title", "") + " " + tags
    desc = topic.get("ta_title", "") + "\n\n" + "\n".join(topic.get("labels", list())) + "\n\n" + tags
    yt_id = upload_youtube_short(yt_tok, out_mp4, title, desc)
    fb_id = upload_facebook_reel(FB_PAGE, FB_TOK, out_mp4, desc)
    if yt_id:
        st.setdefault("recent_videos", list()).append({"video_id": yt_id, "niche": topic.get("niche", "")})
        st["recent_videos"] = st["recent_videos"][-20:]
    st.setdefault("used_ids", list()).append(tid)
    st["runs"] = st.get("runs", 0) + 1
    save_state(st)
    subs, views, likes = metrics.get("subs", 0), metrics.get("views", 0), metrics.get("likes", 0)
    rep = "LIVE (" + slot.upper() + " - " + topic.get("niche", "").upper() + ")\n" + topic.get("ta_title", "") + "\nYT: " + str(yt_id) + " | FB: " + str(fb_id) + "\nSubs: " + str(subs) + " | Views: " + str(views) + " | Likes: " + str(likes)
    send_telegram_report(TG_TOKEN, TG_CHAT_ID, out_mp4, rep)

def main():
    st = load_state()
    ist_now = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    slot = "morning" if ist_now.hour < 14 else "evening"
    if PREVIEW_MODE == "preview_all":
        for t in TOPICS:
            process_topic(t, slot, False, "", st, dict())
        return
    by_niche = [t for t in TOPICS if t.get("niche") == PREVIEW_MODE]
    if by_niche:
        process_topic(next(iter(by_niche)), slot, False, "", st, dict())
        return
    niche = get_niche_for_slot(slot, st.get("niche_scores", dict()))
    used = set(st.get("used_ids", list()))
    pool = [t for t in TOPICS if t.get("niche") == niche and t.get("id") not in used] or [t for t in TOPICS if t.get("id") not in used]
    if not pool:
        st["used_ids"] = list()
        pool = list(TOPICS)
    chosen = next(iter(pool))
    is_live = PREVIEW_MODE == "live"
    yt_tok = get_yt_token(YT_ID, YT_SEC, YT_REF) if is_live else ""
    metrics = fetch_yt_metrics(yt_tok, st) if is_live else dict()
    process_topic(chosen, slot, is_live, yt_tok, st, metrics)
main()
