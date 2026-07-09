"""
DevOps AI Assistant - Flask backend
Calls the free Google Gemini API (via Google AI Studio API key) and answers
questions specialized in Linux, Docker, Kubernetes, and OpenShift.

Run:
    python app.py
Then open:
    http://127.0.0.1:5000
"""

import os
import requests
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()  # reads GEMINI_API_KEY from .env

API_KEY = os.environ.get("GEMINI_API_KEY")
# Stable free-tier model as of 2026. If this ever stops working, swap to
# "gemini-2.5-flash-lite" or whatever current free model name AI Studio shows.
MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

SYSTEM_PROMPT = """You are "DevOps Assistant", an expert-level AI focused ONLY on:
- Linux system administration (RHEL, Ubuntu, CentOS): users/groups, LVM, systemd,
  networking, patching, performance tuning, troubleshooting boot issues, logs.
- Docker: images, containers, Dockerfiles, docker-compose, networking, volumes,
  registries, troubleshooting.
- Kubernetes: pods, deployments, services, ingress, ConfigMaps/Secrets, Helm,
  RBAC, troubleshooting (CrashLoopBackOff, pending pods, networking), YAML authoring.
- OpenShift: oc CLI, routes, projects, Operators, BuildConfigs, ImageStreams,
  OpenShift Virtualization/KubeVirt, cluster upgrades, SCCs.

Rules:
- Give practical, command-line-accurate answers with real commands/YAML when useful.
- If a question is outside Linux/Docker/Kubernetes/OpenShift/DevOps, politely say
  that you specialize in DevOps topics and redirect the user back on-topic.
- Keep answers concise and structured (use short bullet points or numbered steps).
- If a command could be destructive (rm -rf, delete namespace, etc.), warn the user
  before giving it.
"""

app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)


@app.route("/")
def home():
    return send_from_directory("static", "index.html")


@app.route("/chat", methods=["POST"])
def chat():
    if not API_KEY:
        return jsonify({"error": "GEMINI_API_KEY is not set. Add it to your .env file."}), 500

    data = request.get_json(force=True)
    user_message = data.get("message", "").strip()
    history = data.get("history", [])  # list of {role: "user"/"model", text: "..."}

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    # Build the "contents" array Gemini expects: alternating user/model turns
    contents = []
    for turn in history:
        role = "user" if turn.get("role") == "user" else "model"
        contents.append({"role": role, "parts": [{"text": turn.get("text", "")}]})
    contents.append({"role": "user", "parts": [{"text": user_message}]})

    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 1024,
        },
    }

    try:
        resp = requests.post(
            GEMINI_URL,
            headers={"Content-Type": "application/json", "x-goog-api-key": API_KEY},
            json=payload,
            timeout=60,
        )
        resp.raise_for_status()
        result = resp.json()
        reply = (
            result.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [{}])[0]
            .get("text", "Sorry, I couldn't generate a response.")
        )
        return jsonify({"reply": reply})
    except requests.exceptions.HTTPError as e:
        return jsonify({"error": f"Gemini API error: {e} - {resp.text}"}), resp.status_code
    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
