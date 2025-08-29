import os, requests, datetime, time
from dateutil import parser as dtp

def _to_iso(dt):
    # Twitter recent search requires ISO8601 with Z
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")

def build_query(topic_terms, keyword_terms):
    # e.g., (#JournoRequest OR "seeking comment") (cybersecurity OR "EU AI Act") -is:retweet
    kw = " OR ".join([f'("{t}")' if " " in t and not t.startswith("#") else t for t in keyword_terms])
    topics = " OR ".join([f'"{t}"' if " " in t else t for t in topic_terms])
    return f"({kw}) ({topics}) -is:retweet"

def fetch_x_items(cfg):
    if not cfg.X_BEARER_TOKEN:
        return []

    headers = {"Authorization": f"Bearer {cfg.X_BEARER_TOKEN}"}
    base = cfg.X_API_BASE.rstrip("/")
    url = f"{base}/tweets/search/recent"
    start_time = datetime.datetime.utcnow() - datetime.timedelta(hours=24)

    params = {
        "query": build_query(cfg.TOPIC_TERMS, cfg.KEYWORD_TERMS),
        "max_results": min(cfg.X_MAX_RESULTS, 100),
        "tweet.fields": "author_id,created_at,lang,public_metrics,text",
        "expansions": "author_id",
        "user.fields": "username,name,verified",
        "start_time": _to_iso(start_time)
    }

    results = []
    next_token = None
    pages = 0
    while pages < cfg.X_PAGE_LIMIT:
        p = dict(params)
        if next_token:
            p["next_token"] = next_token
        try:
            r = requests.get(url, headers=headers, params=p, timeout=30)
            if r.status_code == 429:
                # rate limit: backoff a bit
                time.sleep(5)
                continue
            r.raise_for_status()
            data = r.json()
        except Exception:
            break

        users = {u["id"]: u for u in data.get("includes", {}).get("users", [])}
        for t in data.get("data", []):
            u = users.get(t["author_id"], {})
            link = f'https://x.com/{u.get("username","")}/status/{t.get("id")}'
            results.append({
                "platform": "X",
                "requester": f'{u.get("name","?")} (@{u.get("username","?")})',
                "outlet": "",
                "created_at": t.get("created_at"),
                "text": t.get("text","").strip(),
                "deadline": "",
                "link": link
            })

        next_token = data.get("meta", {}).get("next_token")
        pages += 1
        if not next_token:
            break

    # Strict filter last 24h (defense in depth)
    cutoff = dtp.isoparse(_to_iso(start_time))
    fresh = []
    for item in results:
        try:
            ts = dtp.isoparse(item["created_at"])
            if ts >= cutoff:
                fresh.append(item)
        except Exception:
            continue
    return fresh
