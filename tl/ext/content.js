// ================================
// ThreatLens - content.js
// ================================

(function() {
  "use strict";

  // Get current URL
  const currentUrl = window.location.href;
  const protocol = window.location.protocol;
  const hostname = window.location.hostname;

  // ❌ Do NOT scan ThreatLens internal extension pages
  if (protocol === "chrome-extension:" || 
      protocol === "moz-extension:" ||
      protocol === "edge-extension:") {
    return;
  }

  // ❌ Do NOT rescan warning page (prevents infinite loop)
  if (currentUrl.includes("warning.html")) {
    return;
  }

  // ❌ Ignore browser internal pages
  if (currentUrl.startsWith("about:") ||
      currentUrl.startsWith("chrome://") ||
      currentUrl.startsWith("edge://") ||
      currentUrl.startsWith("brave://")) {
    return;
  }

  // ❌ Do NOT scan on search engine result pages
  const searchEngines = [
    'google.com',
    'google.co.in',
    'google.co.uk',
    'bing.com',
    'duckduckgo.com',
    'yahoo.com',
    'yandex.com',
    'yandex.ru',
    'baidu.com'
  ];

  const isSearchEngine = searchEngines.some(engine => 
    hostname === engine || 
    hostname === 'www.' + engine ||
    hostname.endsWith('.' + engine)
  );

  if (isSearchEngine) {
    return;
  }

  // ❌ Basic sanity checks
  if (!currentUrl || currentUrl.length < 10) {
    return;
  }

  // ❌ Don't scan localhost or local IPs
  if (hostname === 'localhost' || 
      hostname === '127.0.0.1' ||
      hostname.startsWith('192.168.') ||
      hostname.startsWith('10.') ||
      hostname.match(/^172\.(1[6-9]|2[0-9]|3[0-1])\./)) {
    return;
  }

  // Wait for page to start loading before scanning
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', sendUrlForScanning);
  } else {
    sendUrlForScanning();
  }

  function sendUrlForScanning() {
    try {
      chrome.runtime.sendMessage({
        type: "CHECK_URL",
        url: currentUrl
      }, function(response) {
        // Handle potential errors
        if (chrome.runtime.lastError) {
          console.error("ThreatLens:", chrome.runtime.lastError.message);
        }
      });
    } catch (error) {
      console.error("ThreatLens error:", error);
    }
  }

})();