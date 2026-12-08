// ================================
// ThreatLens - popup.js
// ================================

const urlElement = document.getElementById("url");
const resultElement = document.getElementById("result");
const riskElement = document.getElementById("risk");
const geoElement = document.getElementById("geo");
const scanButton = document.getElementById("scan");

// Auto-scan on popup open
chrome.tabs.query({ active: true, currentWindow: true }, tabs => {
  if (tabs[0]) {
    const url = tabs[0].url;
    displayUrl(url);
    scanUrl(url);
  }
});

// Manual scan button
scanButton.addEventListener("click", () => {
  chrome.tabs.query({ active: true, currentWindow: true }, tabs => {
    if (tabs[0]) {
      const url = tabs[0].url;
      scanUrl(url);
    }
  });
});

function displayUrl(url) {
  try {
    const urlObj = new URL(url);
    urlElement.innerText = urlObj.hostname;
  } catch {
    urlElement.innerText = "Invalid URL";
  }
}

function scanUrl(url) {
  // Check if URL can be scanned
  if (url.startsWith("chrome://") || 
      url.startsWith("edge://") || 
      url.startsWith("about:") ||
      url.startsWith("chrome-extension://")) {
    resultElement.innerHTML = `<b>Cannot scan browser pages</b>`;
    riskElement.innerText = "";
    geoElement.innerText = "";
    return;
  }

  // Show loading state
  resultElement.innerHTML = "Scanning...";
  riskElement.innerText = "";
  geoElement.innerText = "";

  fetch("http://127.0.0.1:5000/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url })
  })
  .then(res => {
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    return res.json();
  })
  .then(data => {
    // Display result based on category or phishing detection
    if (data.blocked_category) {
      const categoryIcons = {
        'betting': '🎰 BETTING SITE',
        'adult': '🔞 ADULT CONTENT',
        'piracy': '🏴‍☠️ PIRACY SITE',
        'illegal': '⚠️ ILLEGAL SITE'
      };
      const displayText = categoryIcons[data.blocked_category] || '🚫 BLOCKED';
      resultElement.innerHTML = `<b class="danger">${displayText} BLOCKED</b>`;
    } else if (data.phishing) {
      resultElement.innerHTML = `<b class="danger">🚨 PHISHING DETECTED</b>`;
    } else {
      resultElement.innerHTML = `<b class="safe">✅ LEGITIMATE</b>`;
    }

    riskElement.innerText = `Risk Score: ${data.risk || 0}/100`;
    geoElement.innerText = `IP: ${data.ip || "Hidden"} | Country: ${data.country || "Unknown"}`;
  })
  .catch(err => {
    resultElement.innerHTML = `<b class="danger">⚠️ Backend not running!</b>`;
    riskElement.innerText = "Please start the Python backend server";
    geoElement.innerText = "";
    console.error("ThreatLens scan error:", err);
  });
}