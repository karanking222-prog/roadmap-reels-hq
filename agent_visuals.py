import os, base64, requests
from PIL import Image

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH

def _vision_match(img_path, subject, gemini_key):
    if not gemini_key or not os.path.exists(img_path):
        return True
    url = HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + "gemini-2.0-flash:generateContent?key=" + gemini_key
    try:
        with open(img_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        prompt = "Does this photo clearly show '" + subject + "'? Reply NO if it shows animals, cartoons, or an unrelated object. Reply ONLY YES or NO."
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

def fetch_verified_photo(query, backup_query, out_jpg, pixabay_key, gemini_key):
    url = HTTPS + "pixabay" + DOT + "com" + SLASH + "api" + SLASH
    for q in (query, backup_query):
        if not q or not pixabay_key:
            continue
        params = {"key": pixabay_key, "q": q, "image_type": "photo", "per_page": 6, "safesearch": "true"}
        try:
            r = requests.get(url, params=params, timeout=15)
            if r.status_code != 200:
                continue
            for h in r.json().get("hits", list()):
                img_url = h.get("largeImageURL") or h.get("webformatURL")
                if not img_url:
                    continue
                ir = requests.get(img_url, timeout=20)
                if ir.status_code == 200 and len(ir.content) > 15000:
                    with open(out_jpg, "wb") as f:
                        f.write(ir.content)
                    Image.open(out_jpg).verify()
                    if _vision_match(out_jpg, q, gemini_key):
                        return out_jpg
        except Exception as e:
            print("Pixabay err:", q, e)
    Image.new("RGB", (1080, 1920), (18, 22, 34)).save(out_jpg)
    return out_jpg
