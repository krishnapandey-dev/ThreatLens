chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.type === "CHECK_URL") {
    const url = message.url;

    fetch("http://127.0.0.1:5000/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url })
    })
    .then(res => res.json())
    .then(data => {
      if (data.phishing) {
        const encodedData = encodeURIComponent(JSON.stringify(data));

        chrome.tabs.update(sender.tab.id, {
          url: chrome.runtime.getURL(
            `warning.html?data=${encodedData}`
          )
        });
      }
    })
    .catch(err => {
      console.error("ThreatLens backend error", err);
    });
  }
});
