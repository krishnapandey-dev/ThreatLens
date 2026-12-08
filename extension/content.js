;(() => {
  "use strict";

  // ❌ Do NOT scan ThreatLens internal extension pages
  if (window.location.protocol === "chrome-extension:") {
    return;
  }

  // ❌ Do NOT rescan warning page (prevents infinite loop)
  if (window.location.href.includes("warning.html")) {
    return;
  }

  // ❌ Ignore browser internal pages
  const href = window.location.href;

  if (
    href.startsWith("about:") ||
    href.startsWith("chrome://") ||
    href.startsWith("edge://")
  ) {
    return;
  }

  // Basic sanity check
  if (!href || href.length < 5) {
    return;
  }

  // Send URL to background script
  chrome.runtime.sendMessage({
    type: "CHECK_URL",
    url: href
  });

})();
