// ================================
// ThreatLens - background.js
// ================================

function extractDomain(url) {
  try {
    const hostname = new URL(url).hostname;
    return hostname.replace(/^www\./, "");
  } catch {
    return null;
  }
}

function isValidUrlToScan(url) {
  if (!url) return false;
  
  // Don't scan extension pages
  if (url.startsWith("chrome-extension://") || 
      url.startsWith("moz-extension://") ||
      url.startsWith("edge-extension://")) {
    return false;
  }
  
  // Don't scan browser internal pages
  if (url.startsWith("about:") || 
      url.startsWith("chrome://") || 
      url.startsWith("edge://") ||
      url.startsWith("brave://")) {
    return false;
  }
  
  // Don't scan search engine result pages
  const domain = extractDomain(url);
  if (!domain) return false;
  
  const searchEngines = [
    'google.com',
    'bing.com',
    'duckduckgo.com',
    'yahoo.com',
    'yandex.com',
    'baidu.com'
  ];
  
  if (searchEngines.includes(domain) || 
      searchEngines.some(se => domain.endsWith('.' + se))) {
    return false;
  }
  
  return true;
}

// Track scanned URLs to prevent duplicate scans
const scannedUrls = new Map();
const SCAN_COOLDOWN = 5000; // 5 seconds cooldown

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.type !== "CHECK_URL") return;

  const url = message.url;
  
  // Validate URL before processing
  if (!isValidUrlToScan(url)) {
    return;
  }
  
  const domain = extractDomain(url);
  if (!domain) return;
  
  // Check cooldown to prevent excessive scanning
  const lastScan = scannedUrls.get(url);
  const now = Date.now();
  if (lastScan && (now - lastScan) < SCAN_COOLDOWN) {
    return;
  }
  scannedUrls.set(url, now);

  chrome.storage.local.get(
    { blockedDomains: [], allowOnceUrl: null },
    (store) => {
      // ===============================
      // DOMAIN BLOCK CHECK
      // ===============================
      if (store.blockedDomains.includes(domain)) {
        const warningData = {
          url,
          risk: 100,
          ip: null,
          country: "Unknown",
          domainBlocked: true,
          blockedDomain: domain
        };
        
        const encoded = encodeURIComponent(JSON.stringify(warningData));
        
        chrome.tabs.update(sender.tab.id, {
          url: chrome.runtime.getURL(`warning.html?data=${encoded}`)
        });
        return;
      }

      // ===============================
      // ALLOW ONCE CHECK
      // ===============================
      if (store.allowOnceUrl === url) {
        chrome.storage.local.remove("allowOnceUrl");
        return;
      }

      // ===============================
      // NORMAL SCAN
      // ===============================
      fetch("http://127.0.0.1:5000/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url })
      })
      .then(res => {
        if (!res.ok) {
          throw new Error(`HTTP error! status: ${res.status}`);
        }
        return res.json();
      })
      .then(data => {
        // Block if: betting site OR high-risk phishing
        if (data.betting_site || (data.phishing && data.risk >= 70)) {
          const encoded = encodeURIComponent(JSON.stringify(data));
          chrome.tabs.update(sender.tab.id, {
            url: chrome.runtime.getURL(`warning.html?data=${encoded}`)
          });
        }
      })
      .catch(err => {
        console.error("ThreatLens scan error:", err);
        // Silently fail - don't block user if backend is down
      });
    }
  );
});

// Clean up old entries from scannedUrls map periodically
setInterval(() => {
  const now = Date.now();
  for (const [url, timestamp] of scannedUrls.entries()) {
    if (now - timestamp > SCAN_COOLDOWN * 2) {
      scannedUrls.delete(url);
    }
  }
}, 30000); // Clean up every 30 seconds