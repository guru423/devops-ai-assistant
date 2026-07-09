# DevOps AI Assistant (Linux · Docker · Kubernetes · OpenShift)

A self-hosted chat assistant that runs on **your laptop**, powered by Google's
**free Gemini API** (via Google AI Studio). It answers questions about Linux,
Docker, Kubernetes, and OpenShift with a specialist system prompt.

---

## What you'll have at the end

- A local web app at `http://127.0.0.1:5000` in your browser
- A chat UI where you type DevOps questions and get answers powered by Gemini
- Everything running on your own machine — nothing sent anywhere except your
  question text going to Google's API

---

## Step 1 — Install Python

You need Python 3.10 or newer.

**Windows:**
1. Go to https://python.org/downloads
2. Download the latest Python 3.x installer
3. Run it — **check the box "Add Python to PATH"** before clicking Install

**macOS:**
```bash
brew install python
```
(If you don't have Homebrew: https://brew.sh)

**Linux:**
```bash
sudo apt update && sudo apt install python3 python3-venv python3-pip -y
```

Verify it worked:
```bash
python3 --version
```

---

## Step 2 — Get your free Gemini API key

1. Go to **https://aistudio.google.com**
2. Sign in with your Google account
3. In the left sidebar, click **"Get API key"**
4. Click **"Create API key"** → let it create a new Google Cloud project for you
5. Copy the key (it looks like `AIzaSy...`) and save it somewhere safe

This key is free — no credit card needed. The free tier gives you real usage
limits on the **Gemini 2.5 Flash** model (roughly 10 requests/minute, several
hundred/day), which is what this project uses by default.

> ⚠️ Never share this key publicly or commit it to GitHub. Treat it like a password.

---

## Step 3 — Get the project files onto your laptop

Extract/copy the project folder (`devops-ai-assistant/`) you downloaded from
this chat onto your laptop, anywhere you like, e.g. `Desktop/devops-ai-assistant`.

The folder should contain:
```
devops-ai-assistant/
├── app.py
├── requirements.txt
├── .env.example
├── static/
│   └── index.html
└── README.md
```

---

## Step 4 — Create a virtual environment and install dependencies

Open a terminal (Command Prompt / PowerShell / Terminal) and navigate into the
folder:

```bash
cd path/to/devops-ai-assistant
```

Create and activate a virtual environment:

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

Your terminal prompt should now show `(venv)` at the start.

Install the required packages:
```bash
pip install -r requirements.txt
```

---

## Step 5 — Add your API key

Copy the example env file:

**Windows:**
```powershell
copy .env.example .env
```

**macOS/Linux:**
```bash
cp .env.example .env
```

Open `.env` in any text editor (Notepad, VS Code, etc.) and paste your key:

```
GEMINI_API_KEY=AIzaSy_your_real_key_here
GEMINI_MODEL=gemini-2.5-flash
PORT=5000
```

Save the file.

---

## Step 6 — Run the app

With the virtual environment still active:

```bash
python app.py
```

You should see output like:
```
 * Running on http://127.0.0.1:5000
```

---

## Step 7 — Open it in your browser

Go to:
```
http://127.0.0.1:5000
```

You'll see a terminal-styled chat interface. Try asking:
- "A pod is stuck in CrashLoopBackOff, how do I debug it?"
- "How do I extend an LVM logical volume without downtime?"
- "Write a Dockerfile for a Python Flask app using multi-stage build"
- "How do I expose a service via an OpenShift route?"

The assistant is instructed (via a system prompt in `app.py`) to specialize in
Linux, Docker, Kubernetes, and OpenShift, and to redirect you if you ask about
something unrelated.

---

## Step 8 (optional) — Access it from your phone or share it temporarily

Right now the app only works on your laptop (`127.0.0.1` = localhost). If you
want to open it from your phone on the same WiFi, or share a temporary public
link with someone:

**Same WiFi network (phone/other device):**
1. Find your laptop's local IP: `ipconfig` (Windows) or `ifconfig`/`ip a` (Mac/Linux) — look for something like `192.168.1.23`
2. On your phone's browser (same WiFi), go to `http://192.168.1.23:5000`

**Temporary public URL (using ngrok):**
1. Install ngrok: https://ngrok.com/download
2. Run: `ngrok http 5000`
3. Ngrok gives you a public URL like `https://abcd1234.ngrok-free.app` — share
   that with anyone, temporarily, while your laptop and the app are running.

> Note: ngrok's free tier URL changes every time you restart it, and stops
> working the moment you close your laptop or stop the app — it's not a
> permanent "hosted" solution, just a way to expose your local app briefly.

---

## Step 9 (optional) — Make it truly "always-on" hosted (beyond your laptop)

If you eventually want this running 24/7 without your laptop needing to be on,
you'd deploy the same code to a free-tier cloud host such as **Render** or
**Railway**:
1. Push this folder to a GitHub repo
2. Create a free account on render.com (or railway.app)
3. Create a new "Web Service" pointing at your repo
4. Set the same `GEMINI_API_KEY` as an environment variable in their dashboard
5. Set the start command to `python app.py`

This is optional — for personal/local use, Steps 1–7 are all you need.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `GEMINI_API_KEY is not set` error | Make sure `.env` exists (not `.env.example`) and has your real key |
| `429` / rate limit errors | You've hit the free tier's per-minute or per-day limit — wait a bit |
| `404 models/... not found` | Google renamed/retired the model — check https://aistudio.google.com for the current free model name and update `GEMINI_MODEL` in `.env` |
| Port 5000 already in use | Change `PORT=5001` in `.env` and restart |
| `pip install` fails | Make sure your venv is activated (you should see `(venv)` in the prompt) |

---

## How it works (quick overview)

- `app.py` — a small Flask server with one route (`/chat`) that forwards your
  message + conversation history to Google's Gemini API, along with a system
  prompt that keeps it focused on Linux/Docker/Kubernetes/OpenShift, and
  returns the reply as JSON.
- `static/index.html` — a single-page chat UI (HTML/CSS/JS, no build step
  needed) that calls `/chat` and renders the conversation.
- Your API key stays in `.env` on your machine and is only sent to Google's
  API over HTTPS — it's never exposed in the frontend code.
