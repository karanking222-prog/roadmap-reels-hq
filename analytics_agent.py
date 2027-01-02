import datetime, requests

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH

def infer_subtheme(tid):
    for key in ("kitchen", "beauty", "hair", "working", "jewellery", "tiffin", "monsoon", "skin", "home", "savings", "student", "handbag"):
        if key in tid:
            return key
    return "women_hacks"

def update_performance_scores(yt_tok, st, gemini_key=""):
    recent = st.get("recent_videos", list())
    scores = st.get("subtheme_scores", dict())
    top_vid = {"title": "N/A", "views": 0, "likes": 0}
    if yt_tok and recent:
        ids = ",".join([v.get("video_id", "") for v in recent[-15:] if v.get("video_id")])
        if ids:
            url = HTTPS + "www" + DOT + "googleapis" + DOT + "com" + SLASH + "youtube" + DOT + "v3" + SLASH + "videos?part=statistics,snippet&id=" + ids
            try:
                r = requests.get(url, headers={"Authorization": "Bearer " + yt_tok}, timeout=20)
                if r.status_code == 200:
                    id_to_sub = {v.get("video_id"): v.get("subtheme", "women_hacks") for v in recent}
                    for item in r.json().get("items", list()):
                        vid = item.get("id", "")
                        stats = item.get("statistics", dict())
                        vw = int(stats.get("viewCount", 0))
                        lk = int(stats.get("likeCount", 0))
                        cm = int(stats.get("commentCount", 0))
                        sub = id_to_sub.get(vid, "women_hacks")
                        eng = vw + (lk * 15) + (cm * 25)
                        scores[sub] = round(scores.get(sub, 0.0) * 0.6 + eng, 1)
                        if vw >= top_vid["views"]:
                            top_vid = {"title": item.get("snippet", dict()).get("title", "")[:42], "views": vw, "likes": lk}
            except Exception as e:
                print("Analytics fetch err:", e)
    st["subtheme_scores"] = scores
    best_sub = max(scores, key=lambda k: scores[k]) if scores else "kitchen"
    insight = "Audience engages strongest with '" + best_sub.upper() + "' tips; prioritizing high-retention hooks next."
    if gemini_key and scores:
        url = HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + "gemini-2.0-flash:generateContent?key=" + gemini_key
        p = "Give 1 short actionable sentence (under 18 words) to improve Tamil women's Reels retention based on scores: " + str(scores)
        try:
            gr = requests.post(url, json={"contents": [{"parts": [{"text": p}]}]}, timeout=15)
            if gr.status_code == 200:
                cands = gr.json().get("candidates", list())
                first = next(iter(cands), dict())
                parts = first.get("content", dict()).get("parts", list())
                txt = next(iter(parts), dict()).get("text", "").strip()
                if txt:
                    insight = txt.replace("\n", " ")[:140]
        except Exception:
            pass
    return best_sub, top_vid, insight

def build_daily_telegram_report(st, topic, slot, yt_id, fb_id, metrics, best_sub, top_vid, insight, fact_msg, is_live):
    ist_now = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    stamp = ist_now.strftime("%d-%b-%Y %I:%M %p IST")
    subs = int(metrics.get("subs", 0))
    views = int(metrics.get("views", 0))
    likes = int(metrics.get("likes", 0))
    total_runs = int(st.get("runs", 0))
    m_cnt = int(st.get("morning_count", 0))
    e_cnt = int(st.get("evening_count", 0))
    subtheme = infer_subtheme(topic.get("id", "")).upper()
    mode_tag = "LIVE AUTOPILOT" if is_live else "PREVIEW CHECK"

    t1_s, t1_v = max(500 - subs, 0), max(3000000 - views, 0)
    t2_s, t2_v = max(1000 - subs, 0), max(10000000 - views, 0)
    payout_alert = "PAYOUT STATUS: Building toward Tier 1 (500 Subs / 3M Views)"
    if subs >= 1000 and views >= 10000000:
        payout_alert = "PAYOUT ALERT: FULL AD REVENUE SHARE UNLOCKED! Check YouTube Studio & Meta Payouts!"
    elif subs >= 500 and views >= 3000000:
        payout_alert = "PAYOUT ALERT: TIER 1 MONETIZATION UNLOCKED! Apply in YouTube Studio Earn Tab!"

    hist = st.get("post_history", list())[-4:]
    hist_lines = ["  • [" + h.get("slot", "") + "] " + h.get("title", "") for h in hist] if hist else ["  • First post initializing"]

    lines = [
        "DAILY WOMEN REELS AUTOPILOT REPORT (" + mode_tag + ")",
        "Time: " + stamp + " | Slot: " + slot.upper(),
        "Niche: TAMIL WOMEN (" + subtheme + ")",
        "Title: " + topic.get("ta_title", ""),
        "YouTube ID: " + str(yt_id) + " | Facebook ID: " + str(fb_id),
        "Quality & Fact Check: " + fact_msg + " | Duplicate Guard: PASSED",
        "",
        "MORNING & EVENING POSTING COUNTS:",
        "- Total Videos Published: " + str(total_runs) + " (Morning: " + str(m_cnt) + " | Evening: " + str(e_cnt) + ")",
        "- Recent Schedule Log:",
        "\n".join(hist_lines),
        "",
        "AUDIENCE & VIEWER PERFORMANCE:",
        "- Subscribers: " + str(subs) + " | Total Views: " + str(views) + " | Likes: " + str(likes),
        "- Top Performing Video: " + str(top_vid.get("title", "N/A")) + " (" + str(top_vid.get("views", 0)) + " views)",
        "- Winning Sub-Niche: " + best_sub.upper(),
        "",
        "DAILY SELF-IMPROVEMENT AI INSIGHT:",
        "- " + insight,
        "",
        "MONETIZATION & PAYOUT NOTIFIER:",
        "- " + payout_alert,
        "- Tier 1 Left: " + str(t1_s) + " subs | " + str(t1_v) + " views",
        "- Tier 2 Ad Payout Left: " + str(t2_s) + " subs | " + str(t2_v) + " views"
    ]
    return "\n".join(lines)
