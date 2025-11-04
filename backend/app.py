from flask import Flask, request, jsonify
import pickle
import numpy as np
from urllib.parse import urlparse
import socket
import requests

app = Flask(__name__)

# ================= LOAD MODEL =================
with open("trained_model_compatible.pkl", "rb") as f:
    model = pickle.load(f)

# ================= FEATURE EXTRACTION =================
def extract_features(url):
    p = urlparse(url)
    domain = p.netloc

    features = [
        len(url),
        url.count("."),
        1 if p.scheme == "https" else 0,
        len(domain),
        1 if "@" in url else 0,
        1 if "-" in domain else 0
    ]

    return np.array(features).reshape(1, -1)

# ================= GEO LOOKUP =================
def geo_lookup(domain):
    try:
        ip = socket.gethostbyname(domain)
        r = requests.get(f"http://ip-api.com/json/{ip}", timeout=5)
        data = r.json()

        return {
            "ip": ip,
            "country": data.get("country", "Unknown")
        }
    except:
        return {
            "ip": None,
            "country": "Unknown"
        }

# ================= API =================
@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    url = data.get("url", "")

    if not url:
        return jsonify({"error": "No URL provided"}), 400

    features = extract_features(url)

    proba = model.predict_proba(features)[0]
    phishing_prob = float(proba[1] * 100)
    legit_prob = float(proba[0] * 100)

    # ✅ FORCE NATIVE PYTHON TYPES
    phishing = bool(phishing_prob >= 50)
    risk = int(phishing_prob)

    domain = urlparse(url).netloc
    geo = geo_lookup(domain)

    response = {
        "url": str(url),
        "phishing": phishing,          # Python bool ✅
        "risk": risk,                  # Python int ✅
        "phishing_probability": phishing_prob,
        "legitimate_probability": legit_prob,
        "ip": geo["ip"],
        "country": geo["country"]
    }

    return jsonify(response)

# ================= RUN =================
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
