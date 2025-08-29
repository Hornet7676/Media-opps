import os, smtplib, ssl, datetime
from email.mime.text import MIMEText
import requests

def write_markdown(items, now, cfg):
    lines = []
    lines.append(f"# Journo requests — last 24h\n")
    lines.append(f"_Generated: {now.strftime('%Y-%m-%d %H:%M %Z')}_\n")
    for it in items:
        created = it.get("created_at","").replace("T"," ").replace("Z","Z")
        lines.append(f"## {it.get('platform')} — {it.get('requester','?')}")
        if it.get("outlet"):
            lines[-1] += f" ({it['outlet']})"
        lines.append(f"**When:** {created}")
        if it.get("text"):
            txt = it['text'].strip().replace('\r','')
            lines.append(txt if len(txt) <= 800 else txt[:800] + '…')
        if it.get("deadline"):
            lines.append(f"**Deadline:** {it['deadline']}")
        if it.get("link"):
            lines.append(f"**Link:** {it['link']}")
        lines.append("")

    return "\n".join(lines).strip() + "\n"

def maybe_post_slack(markdown, cfg):
    url = cfg.SLACK_WEBHOOK_URL
    if not url:
        return
    # Slack basic text post; you can switch to blocks if needed
    payload = {"text": markdown[:39000]}  # Slack max ~40k
    try:
        requests.post(url, json=payload, timeout=15)
    except Exception:
        pass

def maybe_send_email(markdown, cfg):
    if not cfg.EMAIL_SMTP_HOST or not cfg.EMAIL_TO or not cfg.EMAIL_FROM:
        return
    msg = MIMEText(markdown, "plain", "utf-8")
    msg["Subject"] = "Journo requests — last 24h"
    msg["From"] = cfg.EMAIL_FROM
    msg["To"] = cfg.EMAIL_TO
    try:
        ctx = ssl.create_default_context()
        with smtplib.SMTP(cfg.EMAIL_SMTP_HOST, cfg.EMAIL_SMTP_PORT) as server:
            server.starttls(context=ctx)
            if cfg.EMAIL_SMTP_USER and cfg.EMAIL_SMTP_PASS:
                server.login(cfg.EMAIL_SMTP_USER, cfg.EMAIL_SMTP_PASS)
            server.send_message(msg)
    except Exception:
        pass
