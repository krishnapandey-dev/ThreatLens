// ================================
// ThreatLens - warning.js
// ================================

function extractDomain(url) {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return null;
  }
}

/* ---------- Read and validate data ---------- */
const params = new URLSearchParams(window.location.search);
const raw = params.get("data");

if (!raw) {
  document.body.innerHTML = "<h2 style='text-align:center;color:#fff;'>Invalid threat data</h2>";
  throw new Error("ThreatLens: No data parameter found");
}

let data;
try {
  data = JSON.parse(decodeURIComponent(raw));
} catch (error) {
  document.body.innerHTML = "<h2 style='text-align:center;color:#fff;'>Failed to parse threat data</h2>";
  throw new Error("ThreatLens: Invalid JSON data");
}

const currentUrl = data.url;
const currentDomain = extractDomain(currentUrl);

if (!currentUrl || !currentDomain) {
  document.body.innerHTML = "<h2 style='text-align:center;color:#fff;'>Invalid URL in threat data</h2>";
  throw new Error("ThreatLens: Invalid URL");
}

/* ---------- Populate UI ---------- */
document.getElementById("url").innerText = currentUrl;
document.getElementById("risk").innerText = data.risk || 0;
document.getElementById("ip").innerText = data.ip || "Hidden";
document.getElementById("country").innerText = data.country || "Unknown";

/* ---------- Generate reasons ---------- */
const reasonsList = document.getElementById("reasons");
reasonsList.innerHTML = "";

const reasons = [];

// Betting site detection
if (data.betting_site) {
  reasons.push("🎰 Betting/Gambling website detected and blocked");
  reasons.push("ThreatLens blocks all betting and gambling platforms for your safety");
}

if (data.domainBlocked && data.blockedDomain) {
  reasons.push(`This entire domain (${data.blockedDomain}) is in your blocked list`);
}

if (data.risk >= 90) {
  reasons.push("Critical machine-learning phishing probability (90%+ confidence)");
} else if (data.risk >= 70) {
  reasons.push("High machine-learning phishing probability (70%+ confidence)");
}

if (currentUrl.length > 150) {
  reasons.push("Extremely long URL commonly used in phishing attacks");
} else if (currentUrl.length > 100) {
  reasons.push("Unusually long URL often used in phishing attacks");
}

if (currentUrl.startsWith("http://")) {
  reasons.push("Website does not use HTTPS encryption");
}

if (currentUrl.includes("@")) {
  reasons.push("Suspicious '@' symbol detected in URL (phishing technique)");
}

const suspiciousKeywords = ['login', 'signin', 'account', 'verify', 'update', 'secure', 'banking'];
const urlLower = currentUrl.toLowerCase();
if (suspiciousKeywords.some(keyword => urlLower.includes(keyword)) && data.risk >= 50) {
  reasons.push("URL contains sensitive keywords combined with suspicious patterns");
}

if (reasons.length === 0) {
  reasons.push("Multiple high-risk indicators detected by ThreatLens AI");
}

reasons.forEach(reason => {
  const li = document.createElement("li");
  li.innerText = reason;
  reasonsList.appendChild(li);
});

/* ---------- Button elements ---------- */
const continueBtn = document.getElementById("continue");
const blockBtn = document.getElementById("block");
const unblockBtn = document.getElementById("unblock");

/* Show unblock button only if domain is already blocked */
if (data.domainBlocked && data.blockedDomain) {
  unblockBtn.style.display = "inline-block";
  blockBtn.style.display = "none";
}

/* ---- Continue Anyway (allow once) ---- */
continueBtn.addEventListener("click", () => {
  chrome.storage.local.set(
    { allowOnceUrl: currentUrl },
    () => {
      window.location.href = currentUrl;
    }
  );
});

/* ---- Block Domain (permanent) ---- */
blockBtn.addEventListener("click", () => {
  if (!currentDomain) {
    alert("Unable to block - invalid domain");
    return;
  }

  chrome.storage.local.get({ blockedDomains: [] }, (res) => {
    const blocked = res.blockedDomains || [];

    if (blocked.includes(currentDomain)) {
      alert(`Domain "${currentDomain}" is already blocked.`);
      return;
    }

    blocked.push(currentDomain);

    chrome.storage.local.set({ blockedDomains: blocked }, () => {
      alert(`✓ Domain "${currentDomain}" has been permanently blocked.\n\nAll future access attempts will be blocked.`);
      window.close();
    });
  });
});

/* ---- Unblock Domain ---- */
unblockBtn.addEventListener("click", () => {
  if (!currentDomain) {
    alert("Unable to unblock - invalid domain");
    return;
  }

  chrome.storage.local.get({ blockedDomains: [] }, (res) => {
    const blocked = res.blockedDomains || [];
    const updated = blocked.filter(d => d !== currentDomain);

    if (blocked.length === updated.length) {
      alert(`Domain "${currentDomain}" was not in the blocked list.`);
      return;
    }

    chrome.storage.local.set({ blockedDomains: updated }, () => {
      alert(`✓ Domain "${currentDomain}" has been unblocked.\n\nRedirecting to the website...`);
      chrome.storage.local.set({ allowOnceUrl: currentUrl }, () => {
        window.location.href = currentUrl;
      });
    });
  });
});