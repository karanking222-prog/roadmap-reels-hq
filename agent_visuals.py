import os, base64, requests
from PIL import Image
from moviepy.editor import VideoFileClip

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH

def _vision_ok(img_path, subject, gemini_key):
    if not gemini_key or not os.path.exists(img_path):
        return True
    url = HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + "gemini-2.0-flash:generateContent?key=" + gemini_key
    try:
        with open(img_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        prompt = "Does this image fit '" + subject + "'? Reply NO only if it shows an animal, cartoon, or wrong object. Reply YES or NO."
        body = {"contents": [{"parts": [{"text": prompt}, {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}]}
        r = requests.post(url, json=body, timeout=15)
        if r.status_code == 200:
            cands = r.json().get("candidates", list())
            first = next(iter(cands), dict())
            parts = first.get("content", dict()).get("parts", list())
            ans = next(iter(parts), dict()).get("text", "YES").strip().upper()
            return not ans.startswith("NO")
    except Exception as e:
        print("Vision skip:", e)
    return True

def fetch_pixabay_video(query, out_mp4, thumb_jpg, pixabay_key, gemini_key):
    if not pixabay_key:
        return False
    url = HTTPS + "pixabay" + DOT + "com" + SLASH + "api" + SLASH + "videos" + SLASH
    params = {"key": pixabay_key, "q": query, "per_page": 3, "safesearch": "true"}
    try:
        r = requests.get(url, params=params, timeout=15)
        if r.status_code != 200:
            return False
        for h in r.json().get("hits", list()):
            vids = h.get("videos", dict())
            cand = vids.get("small", dict()).get("url") or vids.get("medium", dict()).get("url")
            if not cand:
                continue
            vr = requests.get(cand, timeout=25)
            if vr.status_code == 200 and len(vr.content) > 50000:
                with open(out_mp4, "wb") as f:
                    f.write(vr.content)
                vc = VideoFileClip(out_mp4)
                vc.save_frame(thumb_jpg, t=min(0.5, vc.duration * 0.3))
                vc.close()
                if _vision_ok(thumb_jpg, query, gemini_key):
                    return True
    except Exception as e:
        print("Pixabay vid err:", query, e)
    return False

def fetch_pixabay_photo(query, out_jpg, pixabay_key, gemini_key):
    if not pixabay_key:
        return False
    url = HTTPS + "pixabay" + DOT + "com" + SLASH + "api" + SLASH
    params = {"key": pixabay_key, "q": query, "image_type": "photo", "per_page": 3, "safesearch": "true"}
    try:
        r = requests.get(url, params=params, timeout=15)
        if r.status_code != 200:
            return False
        for h in r.json().get("hits", list()):
            img_url = h.get("largeImageURL") or h.get("webformatURL")
            if not img_url:
                continue
            ir = requests.get(img_url, timeout=20)
            if ir.status_code == 200 and len(ir.content) > 12000:
                with open(out_jpg, "wb") as f:
                    f.write(ir.content)
                Image.open(out_jpg).verify()
                if _vision_ok(out_jpg, query, gemini_key):
                    return True
    except Exception as e:
        print("Pixabay photo err:", query, e)
    return False

def get_step_visual(mode, query, alt_query, prefix, idx, pixabay_key, gemini_key):
    mp4_path = prefix + "_clip_" + str(idx) + ".mp4"
    jpg_path = prefix + "_img_" + str(idx) + ".jpg"
    if idx in (0, 3) and fetch_pixabay_video(query, mp4_path, jpg_path, pixabay_key, gemini_key):
        return ("video", mp4_path, jpg_path)
    if fetch_pixabay_photo(query, jpg_path, pixabay_key, gemini_key):
        return ("image", jpg_path, jpg_path)
    if fetch_pixabay_photo(alt_query, jpg_path, pixabay_key, ""):
        return ("image", jpg_path, jpg_path)
    Image.new("RGB", (1080, 1920), (16, 30, 44)).save(jpg_path)
    return ("image", jpg_path, jpg_path)
