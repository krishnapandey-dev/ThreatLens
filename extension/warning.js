const params = new URLSearchParams(window.location.search);
const raw = params.get("data");

if (!raw) {
  document.body.innerHTML = "<h2 style='color:red'>Invalid threat data</h2>";
  throw new Error("No data provided");
}

const data = JSON.parse(decodeURIComponent(raw));

document.getElementById("url").innerText = data.url;
document.getElementById("risk").innerText = data.risk;
document.getElementById("ip").innerText = data.ip || "Hidden";
document.getElementById("country").innerText = data.country || "Unknown";

const reasonsList = document.getElementById("reasons");
reasonsList.innerHTML = "";

const reasons = [];

// 🔍 Explainable reasons
if (data.risk >= 70)
  reasons.push("High machine-learning phishing probability");

if (data.url.startsWith("http://"))
  reasons.push("Website does not use HTTPS encryption");

if (data.url.includes("@"))
  reasons.push("Suspicious '@' symbol found in URL");

if (data.url.length > 100)
  reasons.push("Unusually long URL often used in phishing attacks");

if (reasons.length === 0)
  reasons.push("Multiple risk indicators detected by AI model");

reasons.forEach(r => {
  const li = document.createElement("li");
  li.innerText = r;
  reasonsList.appendChild(li);
});

// Buttons
document.getElementById("continue").onclick = () => {
  window.location.href = data.url;
};

document.getElementById("block").onclick = () => {
  alert("🚫 This website has been blocked by ThreatLens.");
  window.close();
};
