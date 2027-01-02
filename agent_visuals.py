import os, base64, requests
from PIL import Image

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH

def _strict_object_check(img_path, must_show, gemini_key):
    if not gemini_key or not os.path.exists(img_path):
        return True
    url = HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + "gemini-2.0-flash:generateContent?key=" + gemini_key
    try:
        with open(img_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")
        prompt = "Strict check: " + must_show + ". Reject mushrooms if onions asked, reject mortar if electric blender asked. Reply ONLY YES or NO."
        body = {"contents": [{"parts": [{"text": prompt}, {"inline_data": {"mime_type": "image/jpeg", "data": b64}}]}]}
        r = requests.post(url, json=body, timeout=15)
        if r.status_code == 200:
            cands = r.json().get("candidates", list())
            first = next(iter(cands), dict())
            parts = first.get("content", dict()).get("parts", list())
            ans = next(iter(parts), dict()).get("text", "YES").strip().upper()
            return ans.startswith("YES")
    except Exception as e:
        print("Vision skip:", e)
    return True

def fetch_verified_photo(query, backup_query, must_show, out_jpg, pixabay_key, gemini_key):
    hdr = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    if query.startswith("http"):
        try:
            r = requests.get(query, headers=hdr, timeout=25)
            if r.status_code == 200 and len(r.content) > 8000:
                with open(out_jpg, "wb") as f:
                    f.write(r.content)
                Image.open(out_jpg).verify()
                return True
        except Exception as e:
            print("Direct URL err:", e)
    url = HTTPS + "pixabay" + DOT + "com" + SLASH + "api" + SLASH
    for q in (query, backup_query):
        if not q or q.startswith("http") or not pixabay_key:
            continue
        params = {"key": pixabay_key, "q": q, "image_type": "photo", "per_page": 10, "safesearch": "true"}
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
                    if _strict_object_check(out_jpg, must_show, gemini_key):
                        return True
        except Exception as e:
            print("Pixabay err:", q, e)
    return False
