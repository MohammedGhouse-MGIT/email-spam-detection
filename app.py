"""MailGuard: explainable local spam scoring web app."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).parent
STATIC = ROOT / "static"

SIGNALS = [
    ("urgent", 15, "Urgency language"), ("act now", 22, "Urgency language"),
    ("limited time", 24, "Pressure tactic"), ("risk-free", 18, "Unrealistic promise"),
    ("guaranteed", 15, "Unrealistic promise"), ("free money", 28, "Financial bait"),
    ("wire transfer", 30, "Payment request"), ("verify your account", 28, "Credential request"),
    ("password", 8, "Credential language"), ("click here", 12, "Call to action"),
    ("winner", 18, "Prize claim"), ("congratulations", 8, "Prize claim"),
    ("investment opportunity", 20, "Financial promotion"), ("claim your prize", 24, "Prize claim"),
    ("unsubscribe", -3, "Bulk-mail footer"), ("meeting agenda", -8, "Work context"),
    ("project update", -7, "Work context"), ("invoice attached", 4, "Attachment mention"),
]


def analyze(subject: str, body: str) -> dict:
    text = f"{subject}\n{body}".lower()
    score = 5
    reasons = []
    seen = set()
    for phrase, weight, label in SIGNALS:
        if phrase in text and phrase not in seen:
            score += weight
            seen.add(phrase)
            reasons.append({"label": label, "detail": f'Contains “{phrase}”', "impact": weight})
    urls = re.findall(r"https?://[^\s<>()]+|www\.[^\s<>()]+", text)
    if len(urls) >= 3:
        score += min(18, 6 * (len(urls) - 1))
        reasons.append({"label": "Many links", "detail": f"Found {len(urls)} links", "impact": min(18, 6 * (len(urls) - 1))})
    elif urls:
        score += 4
        reasons.append({"label": "Contains a link", "detail": "Links can lead to unsafe pages", "impact": 4})
    if re.search(r"\b[A-Z]{5,}\b", subject):
        score += 8
        reasons.append({"label": "All-caps subject", "detail": "A word is written in all caps", "impact": 8})
    if len(re.findall(r"!{2,}", text)):
        score += 7
        reasons.append({"label": "Excess punctuation", "detail": "Repeated exclamation marks", "impact": 7})
    score = max(0, min(99, score))
    verdict = "Spam likely" if score >= 60 else "Review carefully" if score >= 30 else "Likely safe"
    if not reasons:
        reasons.append({"label": "No strong warning signs", "detail": "No common spam patterns were detected", "impact": 0})
    return {"score": score, "verdict": verdict, "reasons": reasons, "checked_at": datetime.now(timezone.utc).isoformat()}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def send_bytes(self, data: bytes, content_type: str, status=200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            return self.send_bytes(b'{"status":"online"}', "application/json")
        name = "index.html" if path == "/" else path.lstrip("/")
        target = (STATIC / name).resolve()
        if STATIC.resolve() not in target.parents or not target.is_file():
            return self.send_bytes(b"Not found", "text/plain", 404)
        mime = "text/html; charset=utf-8" if target.suffix == ".html" else "text/css; charset=utf-8" if target.suffix == ".css" else "application/javascript; charset=utf-8"
        self.send_bytes(target.read_bytes(), mime)

    def do_POST(self):
        if urlparse(self.path).path != "/api/analyze":
            return self.send_bytes(b'{"error":"Not found"}', "application/json", 404)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 100_000:
                raise ValueError("Message is too large (100 KB maximum).")
            payload = json.loads(self.rfile.read(length))
            subject, body = str(payload.get("subject", "")), str(payload.get("body", ""))
            if len(subject) + len(body) > 20_000:
                raise ValueError("Please keep the message under 20,000 characters.")
            if not (subject.strip() or body.strip()):
                raise ValueError("Add a subject or message body to analyze.")
            result = analyze(subject, body)
            return self.send_bytes(json.dumps(result).encode(), "application/json")
        except (ValueError, json.JSONDecodeError) as exc:
            return self.send_bytes(json.dumps({"error": str(exc)}).encode(), "application/json", 400)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("MailGuard is ready at http://127.0.0.1:8765  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nMailGuard stopped.")
        server.server_close()
