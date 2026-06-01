#!/usr/bin/env python3
"""
notifier.py — Pipeline notification script.
Sends status notifications to Slack webhook (optional).
"""
import argparse
import json
import sys

try:
    import urllib.request
    import urllib.error
except ImportError:
    pass


def send_slack(webhook_url: str, message: str) -> bool:
    if not webhook_url or webhook_url.strip() == "":
        return False
    payload = json.dumps({"text": message}).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status == 200
    except Exception as exc:
        print(f"[notifier] Slack notification failed: {exc}", file=sys.stderr)
        return False


def main():
    parser = argparse.ArgumentParser(description="Pipeline status notifier")
    parser.add_argument("--status",  required=True, help="Pipeline status (STARTING/SUCCESS/FAILED/ROLLBACK)")
    parser.add_argument("--build",   required=True, help="Build number")
    parser.add_argument("--webhook", default="",    help="Slack webhook URL")
    parser.add_argument("--error",   default="",    help="Error message (optional)")
    parser.add_argument("--action",  default="",    help="Action taken (optional)")
    args = parser.parse_args()

    icons = {
        "STARTING":  "🚀",
        "SUCCESS":   "✅",
        "FAILED":    "❌",
        "ROLLBACK":  "🔧",
    }
    icon = icons.get(args.status.upper(), "ℹ️")
    msg = f"{icon} *Build #{args.build}* — Status: *{args.status}*"
    if args.error:
        msg += f"\n> Error: {args.error}"
    if args.action:
        msg += f"\n> Action: {args.action}"

    print(f"[notifier] {msg}")
    if args.webhook:
        ok = send_slack(args.webhook, msg)
        if ok:
            print("[notifier] Slack notification sent.")
        else:
            print("[notifier] Slack notification skipped (no webhook or failed).")


if __name__ == "__main__":
    main()
