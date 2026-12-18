// TokenWise — Service Worker (MV3 background)
// Handles extension install and icon badge updates.

chrome.runtime.onInstalled.addListener(() => {
  chrome.storage.sync.set({ planTier: 'free' });
});

// Forward plan changes from popup to all active content scripts
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.type === 'PLAN_CHANGE') {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs[0]?.id) {
        chrome.tabs.sendMessage(tabs[0].id, msg).catch(() => {});
      }
    });
  }
  return false;
});
