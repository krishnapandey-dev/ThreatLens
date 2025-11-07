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
