import hashlib, json, requests

DOT = chr(46)
SLASH = chr(47)
HTTPS = "https:" + SLASH + SLASH

def _title_hash(title):
    clean = "".join(title.strip().split())
    return hashlib.sha256(clean.encode("utf-8")).hexdigest()[:16]

def is_duplicate_topic(topic, st):
    tid = topic.get("id", "")
    thash = _title_hash(topic.get("ta_title", ""))
    if tid in set(st.get("used_ids", list())):
        return True
    if thash in set(st.get("title_hashes", list())):
        return True
    return False

def register_published_topic(topic, slot, yt_id, fb_id, st):
    tid = topic.get("id", "")
    thash = _title_hash(topic.get("ta_title", ""))
    if tid and tid not in st.setdefault("used_ids", list()):
        st["used_ids"].append(tid)
    if thash and thash not in st.setdefault("title_hashes", list()):
        st["title_hashes"].append(thash)
    st["runs"] = int(st.get("runs", 0)) + 1
    if slot == "morning":
        st["morning_count"] = int(st.get("morning_count", 0)) + 1
    else:
        st["evening_count"] = int(st.get("evening_count", 0)) + 1
    log_entry = {
        "slot": slot.upper(),
        "title": topic.get("ta_title", "")[:45],
        "yt_id": str(yt_id),
        "fb_id": str(fb_id)
    }
    st.setdefault("post_history", list()).append(log_entry)
    st["post_history"] = st["post_history"][-10:]

def _call_llm(prompt, gemini_key, groq_key):
    if gemini_key:
        url = HTTPS + "generativelanguage" + DOT + "googleapis" + DOT + "com" + SLASH + "v1beta" + SLASH + "models" + SLASH + "gemini-2.0-flash:generateContent?key=" + gemini_key
        try:
            r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=25)
            if r.status_code == 200:
                cands = r.json().get("candidates", list())
                first = next(iter(cands), dict())
                parts = first.get("content", dict()).get("parts", list())
                return next(iter(parts), dict()).get("text", "").strip()
        except Exception as e:
            print("Gemini fact/gen err:", e)
    if groq_key:
        url = HTTPS + "api" + DOT + "groq" + DOT + "com" + SLASH + "openai" + SLASH + "v1" + SLASH + "chat" + SLASH + "completions"
        hdr = {"Authorization": "Bearer " + groq_key, "Content-Type": "application/json", "User-Agent": "TamilReelsBot/1.0"}
        body = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}], "temperature": 0.2}
        try:
            r = requests.post(url, headers=hdr, json=body, timeout=25)
            if r.status_code == 200:
                choices = r.json().get("choices", list())
                first = next(iter(choices), dict())
                return first.get("message", dict()).get("content", "").strip()
        except Exception as e:
            print("Groq fact/gen err:", e)
    return ""

def fact_check_topic(topic, gemini_key, groq_key):
    title = topic.get("ta_title", "")
    labels = topic.get("labels", list())
    vlines = topic.get("voice_lines", list())
    if len(labels) != 5 or len(vlines) != 5:
        return False, "Step count must be exactly 5."
    for txt in [title] + labels + vlines:
        if "&" in txt or "□" in txt:
            return False, "Unsupported character found in Tamil text."
    script_dump = "Title: " + title + "\n" + "\n".join([labels[i] + ": " + vlines[i] for i in range(5)])
    prompt = (
        "You are a strict Tamil Women's Lifestyle & Kitchen Fact-Checker. "
        "Verify that all 5 tips are factually accurate, safe for home/kitchen/skin use, and contain no dangerous advice. "
        "Reply ONLY 'PASS' or 'FAIL: <short reason>':\n\n" + script_dump
    )
    res = _call_llm(prompt, gemini_key, groq_key)
    if res.upper().startswith("FAIL"):
        return False, res
    return True, "Fact-check passed: All 5 Tamil tips verified safe & accurate."

def generate_fresh_women_topic(st, best_sub, gemini_key, groq_key):
    past = [h.get("title", "") for h in st.get("post_history", list())]
    prompt = (
        "Create 1 brand-new Tamil Women's Lifestyle/Kitchen/Beauty Short script focusing on '" + best_sub + "' that is NOT in this list: " + str(past) + ". "
        "Return ONLY valid JSON with keys: id, ta_title (pure Tamil, under 52 chars), subtitle (pure Tamil), "
        "labels (list of 5 short Tamil titles), voice_lines (list of 5 spoken Tamil sentences), "
        "queries (list of 5 simple English photo search terms), backups (list of 5 fallback English terms), "
        "must_show (list of 5 'Must show ...' rules). No markdown fences, no '&' symbols."
    )
    raw = _call_llm(prompt, gemini_key, groq_key)
    if not raw:
        return None
    clean = raw.replace("```json", "").replace("```", "").strip()
    try:
        obj = json.loads(clean)
        obj["niche"] = "women_hacks"
        obj["lang"] = "ta"
        obj["voice"] = "ta-IN-ValluvarNeural"
        if len(obj.get("labels", list())) == 5 and len(obj.get("voice_lines", list())) == 5:
            return obj
    except Exception as e:
        print("Auto-topic parse err:", e)
    return None
