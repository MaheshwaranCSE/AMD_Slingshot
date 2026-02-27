// content.js - Injected into every page

console.log("Interview Integrity Shield: Monitoring Active");

function reportEvent(eventType) {
    chrome.runtime.sendMessage({
        type: "EVENT_TRACKED",
        payload: { eventType }
    });
}

// 1. Window Blur Tracking (e.g. user clicks another window)
window.addEventListener("blur", () => {
    console.log("Window blurred");
    reportEvent("window_blur");
});

window.addEventListener("focus", () => {
    console.log("Window focused");
});

// 2. Tab Switch Tracking (Visibility API)
document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "hidden") {
        console.log("Tab switched or hidden");
        reportEvent("tab_switch");
    } else {
        console.log("Tab visible");
    }
});

// 3. Copy/Paste Tracking
document.addEventListener("copy", () => {
    console.log("Content copied");
    reportEvent("copy_paste");
});

document.addEventListener("paste", () => {
    console.log("Content pasted");
    reportEvent("copy_paste");
});

// 4. Sus Overlay Detection (MutationObserver)
// Many cheating tools inject hidden iframes or fixed UI elements
const observer = new MutationObserver((mutations) => {
    mutations.forEach(mutation => {
        mutation.addedNodes.forEach(node => {
            if (node.nodeType === 1) { // Element node
                const style = window.getComputedStyle(node);
                // Alert if very large overlays or suspicious z-index elements are added dynamically
                if (
                    (style.position === 'absolute' || style.position === 'fixed') &&
                    parseInt(style.zIndex, 10) > 9999
                ) {
                    console.log("Suspicious overlay detected");
                    reportEvent("overlay_detected");
                }
            }
        });
    });
});

observer.observe(document.body, { childList: true, subtree: true });
