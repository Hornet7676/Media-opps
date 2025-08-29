import imaplib, email, datetime, re
from dateutil import parser as dtp

KEYWORDS_PATTERN = re.compile(r"(journ(o|a)request|seeking comment|looking for sources|journalist enquiry|media request)", re.I)

def _since_date():
    # IMAP SINCE is date only; we'll still hard-filter by exact time later.
    dt = (datetime.datetime.utcnow() - datetime.timedelta(hours=24))
    return dt.strftime("%d-%b-%Y")

def fetch_inbox_items(cfg):
    if not cfg.IMAP_HOST or not cfg.IMAP_USER or not cfg.IMAP_PASS:
        return []

    topics = "|".join([re.escape(t) for t in cfg.TOPIC_TERMS])
    TOPICS_PATTERN = re.compile(topics, re.I)

    items = []
    try:
        m = imaplib.IMAP4_SSL(cfg.IMAP_HOST, cfg.IMAP_PORT)
        m.login(cfg.IMAP_USER, cfg.IMAP_PASS)
        m.select(cfg.IMAP_FOLDER)
        typ, data = m.search(None, '(SINCE "{}")'.format(_since_date()))
        if typ != "OK":
            m.logout()
            return []
        for msg_id in data[0].split():
            typ, msgdata = m.fetch(msg_id, '(RFC822)')
            if typ != "OK":
                continue
            raw = msgdata[0][1]
            msg = email.message_from_bytes(raw)
            subject = email.header.make_header(email.header.decode_header(msg.get("Subject",""))).__str__()
            from_hdr = email.header.make_header(email.header.decode_header(msg.get("From",""))).__str__()
            date_hdr = msg.get("Date","")
            try:
                msg_dt = dtp.parse(date_hdr)
            except Exception:
                msg_dt = None

            # Extract body (text/plain preferred)
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        try:
                            body += part.get_payload(decode=True).decode(errors="ignore")
                        except Exception:
                            continue
            else:
                try:
                    body = msg.get_payload(decode=True).decode(errors="ignore")
                except Exception:
                    body = ""

            blob = (subject + "
" + body)
            if KEYWORDS_PATTERN.search(blob) and TOPICS_PATTERN.search(blob):
                created_at = msg_dt.isoformat() if msg_dt else None
                # heuristic outlet extraction
                outlet = ""
                # Minimal parsing; vendors often include outlet in subject/body
                items.append({
                    "platform": "Email",
                    "requester": from_hdr,
                    "outlet": outlet,
                    "created_at": created_at,
                    "text": (subject + "\n" + body[:500]).strip(),
                    "deadline": "",
                    "link": ""  # emails don't have a permalink
                })
        m.logout()
    except Exception:
        return []
    # Strict filter 24h
    if cfg.STRICT_LAST_24H:
        cutoff = datetime.datetime.utcnow() - datetime.timedelta(hours=24)
        fresh = []
        for it in items:
            try:
                ts = dtp.isoparse(it["created_at"])
                if ts.replace(tzinfo=None) >= cutoff:
                    fresh.append(it)
            except Exception:
                continue
        items = fresh
    return items
