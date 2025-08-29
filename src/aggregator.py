from dateutil import parser as dtp

def merge_and_filter(items, cfg):
    # Deduplicate by (platform, text, link)
    seen = set()
    deduped = []
    for it in items:
        key = (it.get("platform"), it.get("text","")[:160], it.get("link",""))
        if key in seen:
            continue
        seen.add(key)
        deduped.append(it)

    # Sort by created_at desc
    def ts_or_min(i):
        try:
            return dtp.isoparse(i.get("created_at"))
        except Exception:
            return dtp.parse("1970-01-01T00:00:00Z")
    deduped.sort(key=ts_or_min, reverse=True)

    return deduped
