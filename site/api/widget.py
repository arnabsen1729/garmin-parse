"""Live summary for the iOS widget. Vercel serves this file at /api/widget."""
import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler
from zoneinfo import ZoneInfo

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
        # Each new query string would skip Vercel's cache and call Garmin again.
        if "?" in self.path:
            return self.reply(404, {"error": "not found"})
        now = datetime.now(INDIA)
        try:
            # /tmp is the only folder a Vercel function can write to.
            summary = fetch_summary(now.date(), health=True, bearer_token_cache_file="/tmp/garmin-token.json")
        except Exception as exc:
            print(f"Widget summary failed: {exc!r}")
            return self.reply(502, {"error": "could not load Garmin data"})
        self.reply(200, summary, f"public, max-age=0, s-maxage={cache_seconds(now)}")

    def reply(self, status: int, body: dict, cache: str = "no-store") -> None:
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", cache)
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())
