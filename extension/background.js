// background.js

let apiEndpoint = "http://127.0.0.1:8000/api/analyze";

// State holds the tracking metrics
let trackingState = {
  tabSwitches: 0,
  copyPasteEvents: 0,
  windowBlurs: 0,
  overlaysDetected: 0
};

// Listen for messages from content scripts
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.type === "EVENT_TRACKED") {
    const { eventType } = message.payload;
    if (eventType === "tab_switch") trackingState.tabSwitches++;
    if (eventType === "copy_paste") trackingState.copyPasteEvents++;
    if (eventType === "window_blur") trackingState.windowBlurs++;
    if (eventType === "overlay_detected") trackingState.overlaysDetected++;
  }
});

// Periodic sending of data to the backend API
setInterval(async () => {
  console.log("Analyzing telemetry...", trackingState);

  if (
    trackingState.tabSwitches === 0 &&
    trackingState.copyPasteEvents === 0 &&
    trackingState.windowBlurs === 0 &&
    trackingState.overlaysDetected === 0
  ) {
    // No events to report
    return;
  }

  // Create a payload to send
  const payload = {
    timestamp: new Date().toISOString(),
    tabSwitches: trackingState.tabSwitches,
    copyPasteEvents: trackingState.copyPasteEvents,
    windowBlurs: trackingState.windowBlurs,
    overlaysDetected: trackingState.overlaysDetected
  };

  try {
    const response = await fetch(apiEndpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        candidate_id: "cand_001", // Hardcoded for prototype
        ...payload
      })
    });

    if (response.ok) {
      console.log("Data sent to backend");
      // Reset state after successful send
      trackingState = {
        tabSwitches: 0,
        copyPasteEvents: 0,
        windowBlurs: 0,
        overlaysDetected: 0
      };
    }
  } catch (err) {
    console.error("Failed to send tracking data to API:", err);
  }
}, 5000); // 5 seconds
