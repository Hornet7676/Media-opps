import os

def _bool(val, default=False):
    if val is None:
        return default
    return str(val).strip().lower() in ("1","true","yes","on")

class Config:
    def __init__(self):
        # X API
        self.X_BEARER_TOKEN = ""
        self.X_API_BASE = "https://api.x.com/2"
        self.X_MAX_RESULTS = 50
        self.X_PAGE_LIMIT = 3

        # Terms
        self.TOPIC_TERMS = ["cybersecurity", "AI security", "EU AI Act", "enterprise tech"]
        self.KEYWORD_TERMS = ["#JournoRequest", "#PRRequest", "#MediaRequest", "looking for sources", "seeking comment"]

        # IMAP
        self.IMAP_HOST = "imap.gmail.com"
        self.IMAP_PORT = 993
        self.IMAP_USER = ""
        self.IMAP_PASS = ""
        self.IMAP_FOLDER = "INBOX"

        # Output
        self.OUTPUT_TO_STDOUT = True
        self.WRITE_MARKDOWN = True
        self.OUTPUT_DIR = "output"
        self.SLACK_WEBHOOK_URL = ""
        self.EMAIL_SMTP_HOST = ""
        self.EMAIL_SMTP_PORT = 587
        self.EMAIL_SMTP_USER = ""
        self.EMAIL_SMTP_PASS = ""
        self.EMAIL_FROM = ""
        self.EMAIL_TO = ""

        # Misc
        self.LOG_LEVEL = "INFO"
        self.TIMEZONE = "UTC"
        self.STRICT_LAST_24H = True

    @classmethod
    def from_env(cls):
        c = cls()
        c.X_BEARER_TOKEN = os.getenv("X_BEARER_TOKEN","").strip()
        c.X_API_BASE = os.getenv("X_API_BASE", c.X_API_BASE)
        c.X_MAX_RESULTS = int(os.getenv("X_MAX_RESULTS", c.X_MAX_RESULTS))
        c.X_PAGE_LIMIT = int(os.getenv("X_PAGE_LIMIT", c.X_PAGE_LIMIT))

        c.TOPIC_TERMS = [s.strip() for s in os.getenv("TOPIC_TERMS", ",".join(c.TOPIC_TERMS)).split(",") if s.strip()]
        c.KEYWORD_TERMS = [s.strip() for s in os.getenv("KEYWORD_TERMS", ",".join(c.KEYWORD_TERMS)).split(",") if s.strip()]

        c.IMAP_HOST = os.getenv("IMAP_HOST", c.IMAP_HOST)
        c.IMAP_PORT = int(os.getenv("IMAP_PORT", c.IMAP_PORT))
        c.IMAP_USER = os.getenv("IMAP_USER", c.IMAP_USER)
        c.IMAP_PASS = os.getenv("IMAP_PASS", c.IMAP_PASS)
        c.IMAP_FOLDER = os.getenv("IMAP_FOLDER", c.IMAP_FOLDER)

        c.OUTPUT_TO_STDOUT = _bool(os.getenv("OUTPUT_TO_STDOUT","true"), True)
        c.WRITE_MARKDOWN = _bool(os.getenv("WRITE_MARKDOWN","true"), True)
        c.OUTPUT_DIR = os.getenv("OUTPUT_DIR", c.OUTPUT_DIR)
        c.SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL","")
        c.EMAIL_SMTP_HOST = os.getenv("EMAIL_SMTP_HOST","")
        c.EMAIL_SMTP_PORT = int(os.getenv("EMAIL_SMTP_PORT", c.EMAIL_SMTP_PORT))
        c.EMAIL_SMTP_USER = os.getenv("EMAIL_SMTP_USER","")
        c.EMAIL_SMTP_PASS = os.getenv("EMAIL_SMTP_PASS","")
        c.EMAIL_FROM = os.getenv("EMAIL_FROM","")
        c.EMAIL_TO = os.getenv("EMAIL_TO","")

        c.LOG_LEVEL = os.getenv("LOG_LEVEL", c.LOG_LEVEL)
        c.TIMEZONE = os.getenv("TIMEZONE", c.TIMEZONE)
        c.STRICT_LAST_24H = _bool(os.getenv("STRICT_LAST_24H","true"), True)
        return c
