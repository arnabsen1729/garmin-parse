"""Live data for the iOS widget, at one secret address. Every other /api/ address serves made-up data."""
import json
import os
from datetime import datetime
from hmac import compare_digest
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from garmin_parse.decoy import build_decoy
from garmin_parse.widget import fetch_summary

INDIA = ZoneInfo("Asia/Kolkata")
MORNING = 7


def cache_seconds(now: datetime) -> int:
    """How long Vercel reuses an answer: a minute by day, and until 7 AM after midnight."""
    if now.hour >= MORNING:
        return 60
    return int((now.replace(hour=MORNING, minute=0, second=0, microsecond=0) - now).total_seconds()) + 1


class handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        secret = os.environ.get("WIDGET_SECRET_NAME", "")
        # Without the secret the widget would show made-up numbers as if they were real.
        if len(secret) < 32:
            print("WIDGET_SECRET_NAME is missing or shorter than 32 characters")
            return self.reply(503, {"error": "unavailable"})
        name = urlsplit(self.path).path.rsplit("/", 1)[-1]
        now = datetime.now(INDIA)
        try:
            if compare_digest(name.encode(), secret.encode()):
                # /tmp is the only folder a Vercel function can write to.
                summary = fetch_summary(now.date(), bearer_token_cache_file="/tmp/garmin-token.json")
            else:
                # The secret in the seed keeps others from working out which answers are made up.
                summary = build_decoy(f"{secret}/{name}", now)
        except Exception as exc:
            print(f"Widget summary failed: {exc!r}")
            return self.reply(502, {"error": "unavailable"})
        self.reply(200, summary, f"public, max-age=0, s-maxage={cache_seconds(now)}")

    def reply(self, status: int, body: dict, cache: str = "no-store") -> None:
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", cache)
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())
