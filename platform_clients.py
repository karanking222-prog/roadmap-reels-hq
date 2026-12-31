import os, json, requests

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH

def get_yt_token(client_id, client_secret, refresh_token):
    if not (client_id and client_secret and refresh_token):
        return ""
    url = HTTPS + "oauth2" + DOT + "googleapis" + DOT + "com" + SLASH + "token"
    data = {
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": refresh_token,
        "grant_type": "refresh_token"
    }
    try:
        r = requests.post(url, data=data, timeout=30)
        if r.status_code == 200:
            return r.json().get("access_token", "")
        print("YT token err:", r.status_code, r.text)
    except Exception as e:
        print("YT token exc:", e)
    return ""

def fetch_yt_metrics(yt_tok, st):
    res = {"subs": 0, "views": 0, "likes": 0}
    if not yt_tok:
        return res
    hdr = {"Authorization": "Bearer " + yt_tok}
    ch_url = HTTPS + "www" + DOT + "googleapis" + DOT + "com" + SLASH + "youtube" + SLASH + "v3" + SLASH + "channels?part=statistics&mine=true"
    try:
        r = requests.get(ch_url, headers=hdr, timeout=25)
        if r.status_code == 200:
            items = r.json().get("items", list())
            first = next(iter(items), dict())
            stats = first.get("statistics", dict())
            res["subs"] = int(stats.get("subscriberCount", 0))
            res["views"] = int(stats.get("viewCount", 0))
    except Exception as e:
        print("YT channel metrics err:", e)
    recent = st.get("recent_videos", list())
    vids = [v.get("video_id") for v in recent if v.get("video_id")]
    if vids:
        v_url = HTTPS + "www" + DOT + "googleapis" + DOT + "com" + SLASH + "youtube" + SLASH + "v3" + SLASH + "videos?part=statistics&id=" + ",".join(vids[-15:])
        try:
            rv = requests.get(v_url, headers=hdr, timeout=25)
            if rv.status_code == 200:
                score_map = dict()
                niche_lookup = {v.get("video_id"): v.get("niche", "") for v in recent}
                total_likes = 0
                for item in rv.json().get("items", list()):
                    vid = item.get("id", "")
                    vs = item.get("statistics", dict())
                    vc = int(vs.get("viewCount", 0))
                    lc = int(vs.get("likeCount", 0))
                    total_likes += lc
                    n = niche_lookup.get(vid, "")
                    if n:
                        score_map[n] = score_map.get(n, 0.0) + vc + (lc * 5.0)
                res["likes"] = total_likes
                if score_map:
                    st["niche_scores"] = score_map
        except Exception as e:
            print("YT video metrics err:", e)
    return res

def upload_youtube_short(yt_tok, video_path, title, desc):
    if not (yt_tok and os.path.exists(video_path)):
        return ""
    init_url = HTTPS + "www" + DOT + "googleapis" + DOT + "com" + SLASH + "upload" + SLASH + "youtube" + SLASH + "v3" + SLASH + "videos?uploadType=resumable&part=snippet,status"
    meta = {
        "snippet": {
            "title": title[:95],
            "description": desc[:4800],
            "tags": ["Shorts", "Tamil", "TamilHealth", "TamilTips"],
            "categoryId": "26"
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False
        }
    }
    hdr = {
        "Authorization": "Bearer " + yt_tok,
        "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Type": "video/mp4"
    }
    try:
        r = requests.post(init_url, headers=hdr, json=meta, timeout=30)
        if r.status_code not in (200, 201):
            print("YT init err:", r.status_code, r.text)
            return ""
        up_url = r.headers.get("Location", "")
        if not up_url:
            return ""
        with open(video_path, "rb") as f:
            vid_bytes = f.read()
        up_hdr = {"Authorization": "Bearer " + yt_tok, "Content-Type": "video/mp4"}
        ru = requests.put(up_url, headers=up_hdr, data=vid_bytes, timeout=180)
        if ru.status_code in (200, 201):
            return ru.json().get("id", "")
        print("YT upload err:", ru.status_code, ru.text)
    except Exception as e:
        print("YT upload exc:", e)
    return ""

def upload_facebook_reel(page_id, page_token, video_path, desc):
    if not (page_id and page_token and os.path.exists(video_path)):
        return ""
    base = HTTPS + "graph" + DOT + "facebook" + DOT + "com" + SLASH + "v21.0" + SLASH + page_id + SLASH + "video_reels"
    try:
        r1 = requests.post(base, data={"upload_phase": "start", "access_token": page_token}, timeout=30)
        if r1.status_code != 200:
            print("FB start err:", r1.status_code, r1.text)
            return ""
        j1 = r1.json()
        vid_id = j1.get("video_id", "")
        up_url = j1.get("upload_url", "")
        if not (vid_id and up_url):
            return ""
        fsize = os.path.getsize(video_path)
        with open(video_path, "rb") as f:
            vdata = f.read()
        uhdr = {
            "Authorization": "OAuth " + page_token,
            "offset": "0",
            "file_size": str(fsize),
            "Content-Type": "application/octet-stream"
        }
        r2 = requests.post(up_url, headers=uhdr, data=vdata, timeout=180)
        if r2.status_code != 200:
            print("FB transfer err:", r2.status_code, r2.text)
            return ""
        fin = {
            "upload_phase": "finish",
            "video_id": vid_id,
            "video_state": "PUBLISHED",
            "description": desc[:2000],
            "access_token": page_token
        }
        r3 = requests.post(base, data=fin, timeout=45)
        if r3.status_code == 200:
            return vid_id
        print("FB finish err:", r3.status_code, r3.text)
    except Exception as e:
        print("FB reel exc:", e)
    return ""

def send_telegram_report(bot_token, chat_id, video_path, caption):
    if not (bot_token and chat_id):
        return
    base = HTTPS + "api" + DOT + "telegram" + DOT + "org" + SLASH + "bot" + bot_token + SLASH
    try:
        if os.path.exists(video_path):
            with open(video_path, "rb") as vf:
                r = requests.post(base + "sendVideo", data={"chat_id": chat_id, "caption": caption[:1000]}, files={"video": vf}, timeout=120)
            if r.status_code == 200:
                return
            print("TG sendVideo fallback:", r.status_code, r.text)
        requests.post(base + "sendMessage", data={"chat_id": chat_id, "text": caption[:4000]}, timeout=30)
    except Exception as e:
        print("TG report exc:", e)
