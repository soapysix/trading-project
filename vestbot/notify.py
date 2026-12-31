"""Notifications through configurable providers. Messages are redacted."""
from __future__ import annotations

import json
import logging
import os
import subprocess
import urllib.request

from .config import redact
from .storage import now_utc

log = logging.getLogger("vestbot.notify")


class Notifier:
    """providers: [{"type": "log"}, {"type": "file"}, {"type": "macos"},
    {"type": "webhook", "url_env": "VESTBOT_WEBHOOK_URL"}]  (URL only ever read from the environment)."""

    def __init__(self, providers, file_path=None):
        self.providers, self.file_path, self.sent = providers or [], file_path, []

    def send(self, event: str, message: str, level: str = "info"):
        message = redact(message)
        self.sent.append((event, message))
        for p in self.providers:
            try:
                getattr(self, "_" + p["type"])(p, event, message, level)
            except Exception as e:  # a broken notifier must never take the bot down
                log.warning("notification provider %s failed: %s", p.get("type"), type(e).__name__)

    def _log(self, p, event, message, level):
        log.log(logging.WARNING if level != "info" else logging.INFO, "[%s] %s", event, message)

    def _file(self, p, event, message, level):
        with open(self.file_path, "a") as f:
            f.write(json.dumps({"ts": str(now_utc()), "event": event, "level": level, "message": message}) + "\n")

    def _macos(self, p, event, message, level):
        script = f'display notification {json.dumps(message)} with title {json.dumps("vestbot: " + event)}'
        subprocess.run(["osascript", "-e", script], timeout=5, check=False, capture_output=True)

    def _webhook(self, p, event, message, level):
        url = os.environ.get(p.get("url_env", "VESTBOT_WEBHOOK_URL"))
        if not url:
            return
        body = json.dumps({"text": f"[{event}] {message}", "content": f"[{event}] {message}"}).encode()
        urllib.request.urlopen(urllib.request.Request(url, body, {"Content-Type": "application/json"}), timeout=10).close()
