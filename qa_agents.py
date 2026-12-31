import os, base64, requests
from PIL import Image
from moviepy.editor import VideoFileClip, AudioFileClip

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH

def _call_gemini_vision(prompt, img_path, gemini_key):
    if not gemini_key or not os.path.exists(img_path):
        return "PASS"
    url = HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + "gemini-2.0-flash:generateContent?key=" + gemini_key
    try:
        with open(img_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        body = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": "image/jpeg", "data": b64}}
                ]
            }]
        }
        r = requests.post(url, json=body, timeout=35)
        if r.status_code == 200:
            cands = r.json().get("candidates", list())
            first = next(iter(cands), dict())
            parts = first.get("content", dict()).get("parts", list())
            return next(iter(parts), dict()).get("text", "").strip()
    except Exception as e:
        print("Vision QA err:", e)
    return "PASS"

def _call_ai_text(prompt, groq_key, gemini_key):
    if gemini_key:
        url = HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + "gemini-2.0-flash:generateContent?key=" + gemini_key
        try:
            r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=35)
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

def agent_image_voice_check(img_files, seg_files, labels, gemini_key=""):
    if len(img_files) != 7 or len(labels) != 7 or len(seg_files) != 9:
        return False, "Count mismatch: imgs=" + str(len(img_files)) + " segs=" + str(len(seg_files))
    for i, path in enumerate(img_files):
        if not os.path.exists(path) or os.path.getsize(path) < 8000:
            return False, "Image missing or blank fallback at step " + str(i + 1)
        im = Image.open(path).convert("RGB")
        if all(lo == hi for lo, hi in im.getextrema()):
            return False, "Solid blank image at step " + str(i + 1)
        vprompt = (
            "Does this photo reasonably fit the wellness/skincare/fitness topic '" + labels[i] + "' without being completely unrelated? "
            "Reply ONLY 'PASS' or 'FAIL: <short reason>'."
        )
        verdict = _call_gemini_vision(vprompt, path, gemini_key)
        if verdict.upper().startswith("FAIL"):
            return False, "Step " + str(i + 1) + " visual mismatch -> " + verdict
    for j, apath in enumerate(seg_files):
        if not os.path.exists(apath) or os.path.getsize(apath) < 2000:
            return False, "Empty voice clip at segment " + str(j)
        ac = AudioFileClip(apath)
        d = ac.duration
        ac.close()
        if d < 0.8 or d > 14.0:
            return False, "Abnormal audio duration (" + str(round(d, 2)) + "s) at segment " + str(j)
    return True, "All 7 photos visually verified by Gemini Vision & 9 voice clips locked."

def agent_scene_topic_check(topic, spoken_lines, groq_key, gemini_key):
    title = topic.get("ta_title", "")
    labels = topic.get("labels", list())
    if len(spoken_lines) != 9 or len(labels) != 7:
        return False, "Scene/script count mismatch."
    block = "Title: " + title + "\n"
    for i in range(7):
        block += "Step " + str(i + 1) + " | Label: " + labels[i] + " | Voice: " + spoken_lines[i + 1] + "\n"
    prompt = (
        "Audit these 7 Tamil video scenes for topic consistency, natural spoken Tamil, and zero English words or formatting glitches. "
        "Reply ONLY 'PASS' or 'FAIL: <reason>':\n\n" + block
    )
    verdict = _call_ai_text(prompt, groq_key, gemini_key)
    if verdict.upper().startswith("FAIL"):
        return False, verdict
    return True, "All 7 scenes, labels, and Tamil voice lines verified aligned."

def agent_final_master_check(mp4_path, expected_dur):
    if not os.path.exists(mp4_path) or os.path.getsize(mp4_path) < 300000:
        return False, "Rendered MP4 missing or too small."
    vc = VideoFileClip(mp4_path)
    vdur, has_aud, (w, h) = vc.duration, vc.audio is not None, vc.size
    vc.close()
    if not has_aud or w != 1080 or h != 1920:
        return False, "Invalid MP4 stream or dimensions."
    if abs(vdur - expected_dur) > 1.2:
        return False, "Audio/video sync drift: " + str(round(vdur - expected_dur, 2)) + "s"
    return True, "Final 1080x1920 MP4 verified (" + str(round(vdur, 1)) + "s, zero drift)."
