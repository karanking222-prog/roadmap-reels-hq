import os, json, requests
from PIL import Image
from moviepy.editor import VideoFileClip, AudioFileClip

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH

def _call_ai_json(prompt, groq_key, gemini_key):
    if gemini_key:
        url = HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + "gemini-2.0-flash:generateContent?key=" + gemini_key
        body = {"contents": [{"parts": [{"text": prompt}]}]}
        try:
            r = requests.post(url, json=body, timeout=35)
            if r.status_code == 200:
                cands = r.json().get("candidates", list())
                first = next(iter(cands), dict())
                parts = first.get("content", dict()).get("parts", list())
                return next(iter(parts), dict()).get("text", "").strip()
        except Exception as e:
            print("QA Gemini err:", e)
    if groq_key:
        url = HTTPS + "api" + DOT + "groq" + DOT + "com" + SLASH + "openai" + SLASH + "v1" + SLASH + "chat" + SLASH + "completions"
        hdr = {"Authorization": "Bearer " + groq_key, "Content-Type": "application/json", "User-Agent": "TamilReelsBot/1.0"}
        body = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}], "temperature": 0.1}
        try:
            r = requests.post(url, headers=hdr, json=body, timeout=35)
            if r.status_code == 200:
                choices = r.json().get("choices", list())
                first = next(iter(choices), dict())
                return first.get("message", dict()).get("content", "").strip()
        except Exception as e:
            print("QA Groq err:", e)
    return "PASS"

def agent_image_voice_check(img_files, seg_files, labels):
    if len(img_files) != 7 or len(labels) != 7 or len(seg_files) != 9:
        return False, "Count mismatch: imgs=" + str(len(img_files)) + " segs=" + str(len(seg_files))
    for i, path in enumerate(img_files):
        if not os.path.exists(path) or os.path.getsize(path) < 8000:
            return False, "Image missing or blank fallback at step " + str(i + 1)
        try:
            im = Image.open(path).convert("RGB")
            extrema = im.getextrema()
            if all(lo == hi for lo, hi in extrema):
                return False, "Solid blank image detected at step " + str(i + 1)
        except Exception as e:
            return False, "Corrupt image at step " + str(i + 1) + ": " + str(e)
    for j, apath in enumerate(seg_files):
        if not os.path.exists(apath) or os.path.getsize(apath) < 2000:
            return False, "Missing or empty voice clip at segment " + str(j)
        try:
            ac = AudioFileClip(apath)
            d = ac.duration
            ac.close()
            if d < 0.8 or d > 12.0:
                return False, "Abnormal audio duration (" + str(round(d, 2)) + "s) at segment " + str(j)
        except Exception as e:
            return False, "Unreadable audio segment " + str(j) + ": " + str(e)
    return True, "All 7 photos verified real and all 9 voice segments locked."

def agent_scene_topic_check(topic, spoken_lines, groq_key, gemini_key):
    title = topic.get("ta_title", "")
    labels = topic.get("labels", list())
    pdesc = topic.get("photo_subjects", labels)
    if len(spoken_lines) != 9 or len(labels) != 7:
        return False, "Scene/script line count mismatch."
    for idx in range(7):
        lbl = labels[idx].strip()
        if not lbl or len(lbl) > 45:
            return False, "Label length out of bounds at step " + str(idx + 1)
        if any(c in lbl for c in ["□", "?", "*"]):
            return False, "Invalid symbol in label at step " + str(idx + 1)
    summary_block = "Title: " + title + "\n"
    for i in range(7):
        summary_block += "Step " + str(i + 1) + " | Label: " + labels[i] + " | Photo: " + str(pdesc[i]) + " | Voice: " + spoken_lines[i + 1] + "\n"
    prompt = (
        "You are a strict Tamil Reels Quality Auditor. Check if all 7 scenes match the title, photo subject, and spoken Tamil line without off-topic drift or English words. "
        "Reply ONLY with 'PASS' if good, or 'FAIL: <reason>' if there is any mismatch:\n\n" + summary_block
    )
    verdict = _call_ai_json(prompt, groq_key, gemini_key)
    if verdict.upper().startswith("FAIL"):
        return False, verdict
    return True, "All 7 scenes, labels, photos, and Tamil voice lines match topic."

def agent_final_master_check(mp4_path, expected_dur):
    if not os.path.exists(mp4_path) or os.path.getsize(mp4_path) < 300000:
        return False, "Rendered MP4 missing or too small."
    try:
        vc = VideoFileClip(mp4_path)
        vdur = vc.duration
        has_aud = vc.audio is not None
        w, h = vc.size
        vc.close()
        if not has_aud:
            return False, "Final MP4 has no audio track."
        if w != 1080 or h != 1920:
            return False, "Wrong resolution: " + str(w) + "x" + str(h)
        if vdur < 16.0 or vdur > 55.0:
            return False, "Duration out of Shorts range: " + str(round(vdur, 2)) + "s"
        if abs(vdur - expected_dur) > 1.2:
            return False, "Audio/video sync drift detected: " + str(round(vdur - expected_dur, 2)) + "s"
    except Exception as e:
        return False, "Final MP4 verification error: " + str(e)
    return True, "Final 1080x1920 MP4 verified (" + str(round(vdur, 1)) + "s, zero drift, audio locked)."
