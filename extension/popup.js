document.getElementById("scan").addEventListener("click", () => {
  chrome.tabs.query({ active: true, currentWindow: true }, tabs => {
    const url = tabs[0].url;

    document.getElementById("url").innerText = url;

    fetch("http://127.0.0.1:5000/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url })
    })
    .then(res => res.json())
    .then(data => {
      if (data.phishing) {
        document.getElementById("result").innerHTML =
          `<b class="danger">🚨 PHISHING DETECTED</b>`;
      } else {
        document.getElementById("result").innerHTML =
          `<b class="safe">✅ LEGITIMATE</b>`;
      }

      document.getElementById("risk").innerText =
        `Risk Score: ${data.risk}/100`;

      document.getElementById("geo").innerText =
        `IP: ${data.ip || "Hidden"} | Country: ${data.country || "Unknown"}`;
    })
    .catch(err => {
      document.getElementById("result").innerText = "Backend not running!";
    });
  });
});
