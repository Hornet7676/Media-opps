import os, sys, json, datetime, pytz
from src.config import Config
from src.x_monitor import fetch_x_items
from src.inbox_monitor import fetch_inbox_items
from src.aggregator import merge_and_filter
from src.outputs import write_markdown, maybe_post_slack, maybe_send_email

def main():
    cfg = Config.from_env()
    now = datetime.datetime.now(pytz.timezone(cfg.TIMEZONE))

    # Collect
    x_items = fetch_x_items(cfg)
    inbox_items = fetch_inbox_items(cfg)

    # Merge + filter (strict last 24h if configured)
    all_items = merge_and_filter(x_items + inbox_items, cfg)

    # Nothing? Exit gracefully
    if not all_items:
        msg = f"[{now.isoformat()}] No results in the last 24h."
        if cfg.OUTPUT_TO_STDOUT:
            print(msg)
        return 0

    # Compose digest
    ts = now.strftime("%Y%m%d_%H%M")
    out_dir = cfg.OUTPUT_DIR
    os.makedirs(out_dir, exist_ok=True)
    latest_path = os.path.join(out_dir, "latest.md")
    stamped_path = os.path.join(out_dir, f"digest_{ts}.md")

    markdown = write_markdown(all_items, now, cfg)
    with open(latest_path, "w", encoding="utf-8") as f:
        f.write(markdown)
    with open(stamped_path, "w", encoding="utf-8") as f:
        f.write(markdown)

    if cfg.OUTPUT_TO_STDOUT:
        print(markdown)

    # Optional outputs
    maybe_post_slack(markdown, cfg)
    maybe_send_email(markdown, cfg)

    return 0

if __name__ == "__main__":
    sys.exit(main())
