#!/usr/bin/env python3
"""
Ticker proxy: a small HTTP server that runs on your computer, on the same
Wi-Fi as the device. Standard library only, no packages to install.

The ESP32 calls it over plain HTTP on port 8080:

  GET /calendar            JSON list of today's events:
                           [{"time": "09:00", "title": "Team sync"}, ...]
  GET /explain?symbol=AMD  Plain text, 2-3 sentences on recent news (about 400 chars max)
  GET /ask?q=...           Plain text answer from Claude (for the Ask AI screen)
  GET /health              "ok"

Keys are read from environment variables. They are never written in this file.
  FINNHUB_KEY         Finnhub key, used for news headlines (optional)
  ANTHROPIC_API_KEY   Claude API key, used for summaries and /ask (optional)

Calendar source:
  macOS:  reads today's events from the Calendar app (default on a Mac).
  Other:  reads proxy/calendar.json (copy calendar.example.json to start).
  Force a source with CALENDAR_SOURCE=file or CALENDAR_SOURCE=applescript.

Run:
  python3 proxy.py                 # listens on all interfaces, port 8080
  python3 proxy.py --host 127.0.0.1  # this computer only (for testing)

Keep it on your home network. Do not port-forward it to the internet.
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CLAUDE_MODEL = "claude-haiku-5-5"
ANTHROPIC_URL = "https://api.anthropic.com/v1/messages"
FINNHUB_NEWS_URL = "https://finnhub.io/api/v1/company-news"
CAL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "calendar.json")
CACHE_SECONDS = 15 * 60          # stock summaries are cached for 15 minutes
MAX_TEXT = 380                   # the device screen fits about 400 characters
SYMBOL_RE = re.compile(r"^[A-Z.]{1,8}$")

_cache = {}                      # key -> (timestamp, text)

APPLESCRIPT_LINES = [
    "set startDay to current date",
    "set time of startDay to 0",
    "set endDay to startDay + (1 * days)",
    'set out to ""',
    'tell application "Calendar"',
    "  repeat with c in calendars",
    "    repeat with e in (every event of c whose start date is greater than or equal to startDay and start date is less than endDay)",
    "      set d to start date of e",
    '      set out to out & (hours of d) & "|" & (minutes of d) & "|" & (summary of e) & linefeed',
    "    end repeat",
    "  end repeat",
    "end tell",
    "return out",
]


# ---------------------------------------------------------------- helpers
def cached(key, fn):
    now = time.time()
    hit = _cache.get(key)
    if hit and now - hit[0] < CACHE_SECONDS:
        return hit[1]
    value = fn()
    _cache[key] = (now, value)
    return value


def http_json(url, headers=None, data=None, timeout=15):
    req = urllib.request.Request(url, headers=headers or {}, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def clean(text):
    """Collapse whitespace and cut to the device's screen size at a sentence end."""
    text = re.sub(r"\s+", " ", text or "").strip()
    if len(text) <= MAX_TEXT:
        return text
    cut = text[:MAX_TEXT]
    end = cut.rfind(". ")
    return cut[: end + 1] if end > 80 else cut


def claude(system, user_text, max_tokens=200):
    """Returns Claude's text, or None if no ANTHROPIC_API_KEY is set."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return None
    body = json.dumps({
        "model": CLAUDE_MODEL,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": user_text}],
    }).encode("utf-8")
    resp = http_json(
        ANTHROPIC_URL,
        headers={
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        data=body,
        timeout=30,
    )
    parts = [b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text"]
    return " ".join(parts).strip() or None


# ---------------------------------------------------------------- calendar
def events_applescript():
    args = ["osascript"]
    for line in APPLESCRIPT_LINES:
        args += ["-e", line]
    out = subprocess.run(args, capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise RuntimeError("Calendar read failed: " + out.stderr.strip()[:200])
    events = []
    for line in out.stdout.splitlines():
        parts = line.split("|", 2)
        if len(parts) != 3:
            continue
        try:
            events.append((int(parts[0]), int(parts[1]), parts[2].strip()))
        except ValueError:
            continue
    events.sort()
    return [{"time": f"{h:02d}:{m:02d}", "title": t} for h, m, t in events][:8]


def events_file():
    with open(CAL_FILE, encoding="utf-8") as f:
        data = json.load(f)
    return [{"time": str(e.get("time", "")), "title": str(e.get("title", ""))} for e in data][:8]


def get_events():
    default = "file" if os.path.exists(CAL_FILE) or sys.platform != "darwin" else "applescript"
    source = os.environ.get("CALENDAR_SOURCE", default)
    return events_file() if source == "file" else events_applescript()


# ---------------------------------------------------------------- stocks and AI
def headlines(symbol):
    token = os.environ.get("FINNHUB_KEY")
    if not token:
        return []
    today = datetime.date.today()
    query = urllib.parse.urlencode({
        "symbol": symbol,
        "from": (today - datetime.timedelta(days=3)).isoformat(),
        "to": today.isoformat(),
        "token": token,
    })
    items = http_json(f"{FINNHUB_NEWS_URL}?{query}")
    if not isinstance(items, list):          # Finnhub returns an error object on a bad key
        return []
    return [i.get("headline", "") for i in items[:6] if i.get("headline")]


def explain(symbol):
    heads = headlines(symbol)
    if not heads:
        return f"No recent headlines for {symbol}. Set FINNHUB_KEY on the proxy computer."
    summary = claude(
        "You write 2-3 short plain-text sentences for a small handheld screen. "
        "Say what the headlines suggest is moving the stock. Do not give investment advice. "
        "No markdown, no lists.",
        f"Stock: {symbol}\nHeadlines:\n- " + "\n- ".join(heads),
    )
    if summary:
        return clean(summary)
    return clean("Recent headlines: " + " | ".join(heads))   # no Claude key: show the raw headlines


def ask(question):
    answer = claude(
        "You are a helpful assistant on a 480x320 handheld screen. Answer in 1-3 short "
        "sentences, plain text, no markdown. You are not a financial advisor: never tell "
        "the user to buy or sell anything.",
        question,
        max_tokens=200,
    )
    if answer is None:
        return "AI is not set up. Set ANTHROPIC_API_KEY on the proxy computer."
    return clean(answer)


# ---------------------------------------------------------------- HTTP server
class Handler(BaseHTTPRequestHandler):
    server_version = "TickerProxy/1.0"

    def log_message(self, fmt, *args):
        # Log the path only: query strings are not logged, so keys never reach the log.
        sys.stderr.write(f"{self.command} {urllib.parse.urlparse(self.path).path}\n")

    def send_text(self, code, body, ctype="text/plain; charset=utf-8"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(url.query)
        try:
            if url.path == "/health":
                return self.send_text(200, "ok")
            if url.path == "/calendar":
                return self.send_text(200, json.dumps(get_events()), "application/json")
            if url.path == "/explain":
                symbol = qs.get("symbol", [""])[0].upper()
                if not SYMBOL_RE.match(symbol):
                    return self.send_text(400, "bad symbol")
                return self.send_text(200, cached("explain:" + symbol, lambda: explain(symbol)))
            if url.path == "/ask":
                question = qs.get("q", [""])[0].strip()[:300]
                if not question:
                    return self.send_text(400, "missing q")
                return self.send_text(200, ask(question))
            return self.send_text(404, "not found")
        except Exception as e:  # short, safe error text for the device
            return self.send_text(502, "proxy error: " + type(e).__name__)


def main():
    ap = argparse.ArgumentParser(description="Ticker proxy server")
    ap.add_argument("--host", default="0.0.0.0",
                    help="0.0.0.0 = reachable from the device (default); 127.0.0.1 = this computer only")
    ap.add_argument("--port", type=int, default=8080)
    args = ap.parse_args()
    print(f"Ticker proxy listening on http://{args.host}:{args.port}  (Ctrl+C to stop)")
    ThreadingHTTPServer((args.host, args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
