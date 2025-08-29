# Journopulse 24h

Monitor **journalist/source requests** posted in the **last 24 hours** across:
- **X/Twitter** (official API) — hashtags/phrases like `#JournoRequest`, `#PRRequest`, `#MediaRequest`, `"looking for sources"`, `"seeking comment"` + your topic terms
- **Email alerts** from **ResponseSource, Qwoted, Connectively (HARO)** — parsed via IMAP from a label/folder you specify

Outputs a single **Markdown digest** (and optionally posts to **Slack** or sends **email**) with: requester, outlet (if present), summary, any deadline text, and a permalink.

> **Design goals:** platform‑compliant (no scraping of walled gardens), fresh (strict 24h window), simple to deploy (Docker or bare Python).

---

## Quickstart

### 1) Clone and configure
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys and inbox details
```

### 2) Run once
```bash
python -m src.main
# Digest is written to ./output/latest.md
```

### 3) Schedule (cron, every 2 hours on weekdays as an example)
```bash
# 9,11,13,15,17 UK (Mon-Fri)
0 9,11,13,15,17 * * 1-5 cd /path/to/journopulse-24h && /path/to/.venv/bin/python -m src.main >> cron.log 2>&1
```

### 4) Docker (optional)
```bash
docker build -t journopulse-24h .
docker run --rm --env-file .env -v $(pwd)/output:/app/output journopulse-24h
```

---

## Features

- **X monitor**: Uses the official search endpoint to retrieve recent posts; builds a query from your keywords and topic terms; dedupes and filters to last 24h.
- **Inbox monitor**: Reads a single IMAP folder/label (e.g., where you route **ResponseSource/Qwoted/HARO** alerts), matches on phrases like _"seeking comment"_ & your topics; filters to last 24h.
- **Aggregator**: Merges results, removes dupes, sorts by time, and emits clean Markdown with requester/outlet/deadline/link.
- **Outputs**: Writes **output/latest.md** and a timestamped file; (optional) posts to **Slack** or sends **email**.

> **Note:** LinkedIn public post content is not included due to access restrictions and ToS; rely on X and vendor email alerts for freshness.

---

## Configuration (.env)

See **.env.example** for all variables. Minimum you need:

```
# --- Required for X monitor ---
X_BEARER_TOKEN="YOUR_X_API_BEARER_TOKEN"

# --- IMAP inbox for vendor alerts (optional but recommended) ---
IMAP_HOST="imap.gmail.com"
IMAP_PORT=993
IMAP_USER="you@example.com"
IMAP_PASS="app_password_or_oauth_token"
IMAP_FOLDER="INBOX/JournoAlerts"  # or just INBOX

# --- Topics & keyword phrases ---
TOPIC_TERMS="cybersecurity,AI security,EU AI Act,enterprise tech"
KEYWORD_TERMS="#JournoRequest,#PRRequest,#MediaRequest,looking for sources,seeking comment"

# --- Output options ---
OUTPUT_TO_STDOUT=true
WRITE_MARKDOWN=true
SLACK_WEBHOOK_URL=
EMAIL_SMTP_HOST=
EMAIL_SMTP_PORT=587
EMAIL_SMTP_USER=
EMAIL_SMTP_PASS=
EMAIL_FROM=
EMAIL_TO=
```

> Keep **TOPIC_TERMS** tight for quality (e.g., `cybersecurity,EU AI Act,ransomware,data breach`).

---

## Security & rate limits

- Uses only **official X API** and **your email inbox** for platform content (no scraping).
- X recent search covers the last 7 days; we **hard‑filter to last 24h**.
- IMAP `SINCE` is date‑based; we also parse the message `Date` header to apply a **24h** cutoff precisely.

---

## What you get

- `output/latest.md` – a digest like:

```
## X — @reporter (Outlet), 2025-08-29 10:22Z
“Seeking comment on AI‑driven cyberattacks …”
Deadline: COB today
Link: https://x.com/reporter/status/1234567890
```

- (Optional) The same text posted to Slack or emailed to a distribution list.

---

## Troubleshooting

- **No results:** Widen TOPIC_TERMS slightly, or increase run frequency. Make sure your X API key includes access to **recent search**.
- **IMAP auth issues:** For Gmail, enable **App Passwords** (or OAuth) and confirm the folder name.
- **Slack 400**: Usually a malformed webhook URL or message too long; this tool truncates long posts by default.

---

## License

MIT


---

## GitHub Actions (hands‑off cloud runs)

This repo includes `.github/workflows/Journopulse 24h` which runs:
- **On demand** via *Run workflow*, and
- **On schedule** at **09:00, 11:00, 13:00, 15:00, 17:00 (Europe/London)** on weekdays (cron expressed in UTC).

### Set up in your repo
1. Create a new **private** GitHub repo and upload these files (or push via git).
2. In **Settings → Secrets and variables → Actions** add:
   - **Secrets** (recommended): `X_BEARER_TOKEN` (required), optionally IMAP/SMTP/Slack secrets shown in the workflow.
   - **Variables** (optional): `TOPIC_TERMS`, `KEYWORD_TERMS` to override defaults.
3. Go to **Actions → Journopulse 24h → Run workflow** to test.
4. Each run uploads the digest as an **artifact** `journopulse-digest` and also writes `output/latest.md` in the repo workspace. If you set `SLACK_WEBHOOK_URL` or email SMTP secrets, notifications are sent automatically.

> Tip: Keep terms tight (e.g., `cybersecurity,EU AI Act,ransomware`) for fewer false positives.
