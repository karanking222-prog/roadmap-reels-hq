import os, json, urllib.request, urllib.parse
DOT, SLASH, NL = chr(46), chr(47), chr(10)
HTTPS = "https:" + SLASH + SLASH
def http_json(url, payload=None, headers=None, form=False):
    hdrs = {"User-Agent": "TamilReelsBot/1.0"}
    data = None
    if payload is not None:
        hdrs["Content-Type"] = "application/x-www-form-urlencoded" if form else "application/json"
        data = (urllib.parse.urlencode(payload) if form else json.dumps(payload)).encode("utf-8")
    if headers: hdrs.update(headers)
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=hdrs), timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))
def yt_access_token(yt_id, yt_sec, yt_ref):
    res = http_json(HTTPS + "oauth2" + DOT + "googleapis" + DOT + "com" + SLASH + "token", {"client_id": yt_id, "client_secret": yt_sec, "refresh_token": yt_ref, "grant_type": "refresh_token"}, form=True)
    return res["access_token"]
def upload_youtube_short(token, filepath, title, niche):
    meta = json.dumps({"snippet": {"title": f"{title} #Shorts #Tamil", "description": f"{title} | {niche} #Shorts #TamilHealth #TamilSkincare", "categoryId": "26"}, "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}).encode("utf-8")
    q = urllib.parse.urlencode({"uploadType": "resumable", "part": "snippet,status"})
    init_req = urllib.request.Request(HTTPS + "www" + DOT + "googleapis" + DOT + "com" + SLASH + "upload" + SLASH + "youtube" + SLASH + "v3" + SLASH + "videos?" + q, data=meta, headers={"Authorization": "Bearer " + token, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4"})
    with urllib.request.urlopen(init_req, timeout=45) as resp:
        up_url = resp.headers["Location"]
    with open(filepath, "rb") as vf:
        vbytes = vf.read()
    with urllib.request.urlopen(urllib.request.Request(up_url, data=vbytes, headers={"Content-Type": "video/mp4"}), timeout=120) as uresp:
        return json.loads(uresp.read().decode("utf-8"))["id"]
def upload_facebook_reel(fb_page_id, fb_token, filepath, title, niche):
    if not (fb_page_id and fb_token): return ""
    try:
        base_api = HTTPS + "graph" + DOT + "facebook" + DOT + "com" + SLASH + "v21.0" + SLASH + fb_page_id + SLASH + "video_reels"
        init_res = http_json(base_api, {"upload_phase": "start", "access_token": fb_token})
        vid_id, up_url = init_res["video_id"], init_res["upload_url"]
        with open(filepath, "rb") as vf:
            vbytes = vf.read()
        with urllib.request.urlopen(urllib.request.Request(up_url, data=vbytes, headers={"Authorization": "OAuth " + fb_token, "offset": "0", "file_size": str(len(vbytes)), "Content-Type": "application/octet-stream"}), timeout=120) as uresp:
            uresp.read()
        fin_res = http_json(base_api, {"upload_phase": "finish", "video_id": vid_id, "video_state": "PUBLISHED", "description": f"{title} | {niche} #Reels #TamilHealth #TamilSkincare", "access_token": fb_token})
        return vid_id if fin_res.get("success") else vid_id
    except Exception as e:
        print("FB Reel error:", e)
        return ""
def send_telegram_report(tg_token, tg_chat_id, filepath, report_text):
    boundary = "----TamilDualAgentBoundary7MA4YWxkTrZu0gW"
    with open(filepath, "rb") as vf:
        vbytes = vf.read()
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{tg_chat_id}\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{report_text[:1000]}\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"final_short.mp4\"\r\nContent-Type: video/mp4\r\n\r\n").encode("utf-8") + vbytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    with urllib.request.urlopen(urllib.request.Request(HTTPS + "api" + DOT + "telegram" + DOT + "org" + SLASH + "bot" + tg_token + SLASH + "sendVideo", data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}), timeout=60) as resp:
        print("Telegram sendVideo response:", resp.read().decode("utf-8"))
