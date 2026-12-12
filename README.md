<div align="center">

# ✳ MailGuard
### A clearer view of what lands in your inbox.

**Real-time email spam assessment · Explainable signals · Local and private**

![Python](https://img.shields.io/badge/Python-3.9%2B-70e0c0?style=for-the-badge&labelColor=172431)
![Dependencies](https://img.shields.io/badge/Dependencies-None-70e0c0?style=for-the-badge&labelColor=172431)
![Privacy](https://img.shields.io/badge/Processing-100%25%20local-70e0c0?style=for-the-badge&labelColor=172431)

</div>

---

MailGuard is a small, self-contained web application for checking suspicious email text. Paste a subject and message to see a live risk score, a plain-language verdict, and the signals that contributed to the score. The responsive interface runs in your browser while Python serves a local API on your computer.

> **Important:** This is an educational, explainable heuristic scanner. It is not a trained machine-learning product, mail gateway, or guarantee of safety. A low score does not prove a message is genuine. Verify unexpected links and payment or credential requests independently.

## ✨ Highlights

- **Live local API:** Python's built-in HTTP server scores each submitted message immediately.
- **Readable explanations:** see the words, link patterns, punctuation, or context that changed the score.
- **Private processing:** messages are handled in memory on your device; the app has no upload, database, tracking, or mailbox access.
- **A polished interface:** responsive dark dashboard, risk meter, example messages, and signal breakdown.
- **No package installation:** Python standard library only.
- **Guardrails:** input size limits and validation are built in.

## ▶ Run it

Install Python 3.9 or newer, then open a terminal in the extracted project folder and run:

```bash
python app.py
```

On systems where Python is named `python3`:

```bash
python3 app.py
```

Open **http://127.0.0.1:8765** in your browser. Keep the terminal open while using the app. Press **Ctrl+C** in that terminal to stop it.

## 🖥 Execution preview

The screenshots below show the app interface and its example-message analysis. The `static` files render the exact same interface when you run the app.

### Scanner — ready for a message

![MailGuard scanner interface](docs/live-empty.png)

### Live analysis — suspicious offer example

![MailGuard spam analysis example](docs/screenshot-analysis.svg)

The app includes **Everyday email** and **Suspicious offer** sample buttons so you can see both lower-risk and higher-risk results immediately.

## 🔄 How a scan works

```mermaid
flowchart LR
    A[Paste subject and body] --> B[Browser sends local request]
    B --> C[Python validates message]
    C --> D[Match explainable signals]
    D --> E[Clamp score from 0 to 99]
    E --> F[Return score and reasons]
    F --> G[Render verdict and risk meter]
```

### Scoring flow

![MailGuard scoring flowchart](docs/flowchart.svg)

## 🧭 Verdict guide

| Score | Verdict | Suggested response |
|---:|---|---|
| 0–29 | Likely safe | Still verify unexpected requests and links. |
| 30–59 | Review carefully | Check the sender and context using a trusted channel. |
| 60–99 | Spam likely | Avoid links, attachments, and requests for money or credentials. |

Signals include urgency phrases, prize or financial bait, credential requests, links, all-caps subject words, repeated exclamation marks, and a small set of ordinary work-context phrases. The weights are intentionally visible in [`app.py`](app.py), making the demo easy to inspect and adjust.

## 🧱 Project layout

```text
mailguard/
├── app.py                    # Local HTTP server and scoring rules
├── requirements.txt          # Documents the no-dependency setup
├── README.md
├── static/
│   ├── index.html             # Dashboard structure
│   ├── style.css              # Responsive visual design
│   └── app.js                 # Live scan interactions
└── docs/
    ├── flowchart.svg
    ├── screenshot-empty.svg
    └── screenshot-analysis.svg
```

## 🔌 Local API

`POST /api/analyze` accepts JSON:

```json
{"subject":"Please verify your account","body":"Act now and click here: https://example.com"}
```

It returns a score, verdict, contributing reasons, and scan time. `GET /api/health` returns the local service status. The server listens only on `127.0.0.1` by default.

## Privacy

MailGuard does not read email accounts, persist message text, or transmit message content. The scoring endpoint is local. The CSS references Google Fonts for optional typography; if you are offline, the interface uses local system fonts. For a fully offline deployment, remove the `@import` at the top of `static/style.css`.

## License

MIT. See [LICENSE](LICENSE).

<div align="center"><sub>Made to make suspicious messages easier to inspect. Keep your judgment in the loop.</sub></div>
