import os, base64, urllib.parse, requests
from PIL import Image
from moviepy.editor import VideoFileClip

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH

def _vision_check(img_path, subject, gemini_key):
    if not gemini_key or not os.path.exists(img_path):
        return True
    url = HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + "gemini-2.0-flash:generateContent?key=" + gemini_key
    try:
        with open(img_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        prompt = "Does this image clearly show '" + subject + "' without being completely unrelated? Reply ONLY YES or NO."
        body = {"contents": [{"parts": [{"text": prompt}, {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}]}
        r = requests.post(url, json=body, timeout=30)
        if r.status_code == 200:
            cands = r.json().get("candidates", list())
            first = next(iter(cands), dict())
            parts = first.get("content", dict()).get("parts", list())
            ans = next(iter(parts), dict()).get("text", "YES").strip().upper()
            return not ans.startswith("NO")
    except Exception as e:
        print("Vision check skip:", e)
    return True

def fetch_pixabay_video(query, out_mp4, thumb_jpg, pixabay_key, gemini_key):
    if not pixabay_key:
        return False
    url = HTTPS + "pixabay" + DOT + "com" + SLASH + "api" + SLASH + "videos" + SLASH
    params = {"key": pixabay_key, "q": query, "per_page": 6, "safesearch": "true"}
    try:
        r = requests.get(url, params=params, timeout=25)
        if r.status_code != 200:
            return False
        hits = r.json().get("hits", list())
        for h in hits:
            vids = h.get("videos", dict())
            cand = vids.get("medium", dict()).get("url") or vids.get("small", dict()).get("url")
            if not cand:
                continue
            vr = requests.get(cand, timeout=45)
            if vr.status_code == 200 and len(vr.content) > 80000:
                with open(out_mp4, "wb") as f:
                    f.write(vr.content)
                vc = VideoFileClip(out_mp4)
                vc.save_frame(thumb_jpg, t=min(0.5, vc.duration * 0.3))
                vc.close()
                if _vision_check(thumb_jpg, query, gemini_key):
                    return True
    except Exception as e:
        print("Pixabay vid err:", query, e)
    return False

def fetch_ai_image(prompt, out_jpg):
    enc = urllib.parse.quote(prompt + ", vertical 9:16, ultra clean, photorealistic, high contrast, no text")
    url = HTTPS + "image" + DOT + "pollinations" + DOT + "ai" + SLASH + "prompt" + SLASH + enc + "?width=1080&height=1920&nologo=true"
    hdr = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    try:
        r = requests.get(url, headers=hdr, timeout=45)
        if r.status_code == 200 and len(r.content) > 15000:
            with open(out_jpg, "wb") as f:
                f.write(r.content)
            Image.open(out_jpg).verify()
            return True
    except Exception as e:
        print("AI img err:", e)
    return False

def get_step_visual(mode, query, ai_prompt, prefix, idx, pixabay_key, gemini_key):
    mp4_path = prefix + "_clip_" + str(idx) + ".mp4"
    jpg_path = prefix + "_img_" + str(idx) + ".jpg"
    if mode == "video" and fetch_pixabay_video(query, mp4_path, jpg_path, pixabay_key, gemini_key):
        return ("video", mp4_path, jpg_path)
    if fetch_ai_image(ai_prompt, jpg_path):
        return ("image", jpg_path, jpg_path)
    if fetch_pixabay_video(query, mp4_path, jpg_path, pixabay_key, ""):
        return ("video", mp4_path, jpg_path)
    Image.new("RGB", (1080, 1920), (18, 32, 46)).save(jpg_path)
    return ("image", jpg_path, jpg_path)
