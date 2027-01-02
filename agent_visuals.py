import os, base64, time, requests
from PIL import Image
from moviepy.editor import VideoFileClip

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH

def _strict_vision_check(img_path, subject, gemini_key):
    if not gemini_key or not os.path.exists(img_path):
        return True
    url = HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + "gemini-2.0-flash:generateContent?key=" + gemini_key
    try:
        with open(img_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        prompt = (
            "Strict visual check: Does this image accurately depict '" + subject + "'? "
            "Reply NO if it shows animals, cartoons, 3D mannequins, whiteboards, or unrelated objects. Reply ONLY YES or NO."
        )
        body = {"contents": [{"parts": [{"text": prompt}, {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}]}
        r = requests.post(url, json=body, timeout=30)
        if r.status_code == 200:
            cands = r.json().get("candidates", list())
            first = next(iter(cands), dict())
            parts = first.get("content", dict()).get("parts", list())
            ans = next(iter(parts), dict()).get("text", "YES").strip().upper()
            return ans.startswith("YES")
        time.sleep(1.5)
    except Exception as e:
        print("Vision err:", e)
    return False

def fetch_pixabay_video(query, out_mp4, thumb_jpg, pixabay_key, gemini_key):
    if not pixabay_key:
        return False
    url = HTTPS + "pixabay" + DOT + "com" + SLASH + "api" + SLASH + "videos" + SLASH
    params = {"key": pixabay_key, "q": query, "per_page": 10, "safesearch": "true"}
    try:
        r = requests.get(url, params=params, timeout=25)
        if r.status_code != 200:
            return False
        for h in r.json().get("hits", list()):
            vids = h.get("videos", dict())
            cand = vids.get("medium", dict()).get("url") or vids.get("small", dict()).get("url")
            if not cand:
                continue
            vr = requests.get(cand, timeout=45)
            if vr.status_code == 200 and len(vr.content) > 80000:
                with open(out_mp4, "wb") as f:
                    f.write(vr.content)
                vc = VideoFileClip(out_mp4)
                vc.save_frame(thumb_jpg, t=min(0.6, vc.duration * 0.3))
                vc.close()
                if _strict_vision_check(thumb_jpg, query, gemini_key):
                    return True
    except Exception as e:
        print("Pixabay vid err:", query, e)
    return False

def fetch_pixabay_photo(query, out_jpg, pixabay_key, gemini_key):
    if not pixabay_key:
        return False
    url = HTTPS + "pixabay" + DOT + "com" + SLASH + "api" + SLASH
    params = {"key": pixabay_key, "q": query, "image_type": "photo", "orientation": "vertical", "per_page": 10, "safesearch": "true"}
    try:
        r = requests.get(url, params=params, timeout=25)
        if r.status_code != 200:
            return False
        for h in r.json().get("hits", list()):
            img_url = h.get("largeImageURL") or h.get("webformatURL")
            if not img_url:
                continue
            ir = requests.get(img_url, timeout=30)
            if ir.status_code == 200 and len(ir.content) > 15000:
                with open(out_jpg, "wb") as f:
                    f.write(ir.content)
                Image.open(out_jpg).verify()
                if _strict_vision_check(out_jpg, query, gemini_key):
                    return True
    except Exception as e:
        print("Pixabay photo err:", query, e)
    return False

def get_step_visual(mode, query, alt_query, prefix, idx, pixabay_key, gemini_key):
    mp4_path = prefix + "_clip_" + str(idx) + ".mp4"
    jpg_path = prefix + "_img_" + str(idx) + ".jpg"
    if fetch_pixabay_video(query, mp4_path, jpg_path, pixabay_key, gemini_key):
        return ("video", mp4_path, jpg_path)
    if fetch_pixabay_video(alt_query, mp4_path, jpg_path, pixabay_key, gemini_key):
        return ("video", mp4_path, jpg_path)
    if fetch_pixabay_photo(query, jpg_path, pixabay_key, gemini_key):
        return ("image", jpg_path, jpg_path)
    if fetch_pixabay_photo(alt_query, jpg_path, pixabay_key, gemini_key):
        return ("image", jpg_path, jpg_path)
    Image.new("RGB", (1080, 1920), (16, 30, 44)).save(jpg_path)
    return ("image", jpg_path, jpg_path)
