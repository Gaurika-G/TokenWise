// TokenWise — Content Script
// Detects the AI platform, finds the prompt input, runs analysis on each keystroke.

const PLATFORMS = {
  'chat.openai.com':    { name: 'ChatGPT',  selectors: ['#prompt-textarea', 'textarea[placeholder]', '[contenteditable="true"][data-id]'] },
  'chatgpt.com':        { name: 'ChatGPT',  selectors: ['#prompt-textarea', 'textarea[placeholder]', '[contenteditable="true"][data-id]'] },
  'claude.ai':          { name: 'Claude',   selectors: ['[contenteditable="true"].ProseMirror', 'div[contenteditable="true"]', 'textarea'] },
  'gemini.google.com':  { name: 'Gemini',   selectors: ['rich-textarea .ql-editor', '[contenteditable="true"]', 'textarea'] },
};

function getPlatform() {
  const host = window.location.hostname;
  return PLATFORMS[host] || null;
}

function getPromptText(el) {
  if (!el) return '';
  if (el.tagName === 'TEXTAREA') return el.value;
  return el.innerText || el.textContent || '';
}

function findPromptInput(selectors) {
  for (const sel of selectors) {
    const el = document.querySelector(sel);
    if (el) return el;
  }
  return null;
}

let debounceTimer = null;
let lastText = '';
let panel = null;
let planTier = 'free';

function runAnalysis(text) {
  if (!text || text.trim().length < 3) {
    if (panel) {
      const body = panel.querySelector('#tw-body');
      if (body) body.innerHTML = '<p class="tw-muted">Start typing to see recommendations…</p>';
    }
    return;
  }

  const result = window.TokenWiseRouter.route(text, planTier);
  if (!result || !panel) return;

  const body = panel.querySelector('#tw-body');
  if (body) {
    body.innerHTML = window.TokenWiseOverlay.renderResult(result);
  }

  // Auto-show panel if it has content
  if (!panel.classList.contains('tw-visible') && text.trim().length > 10) {
    panel.classList.remove('tw-hidden');
    panel.classList.add('tw-visible');
    document.getElementById('tokenwise-toggle')?.classList.add('tw-panel-open');
  }
}

function attachListener(el) {
  const handler = () => {
    const text = getPromptText(el);
    if (text === lastText) return;
    lastText = text;
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => runAnalysis(text), 400);
  };

  el.addEventListener('input', handler);
  el.addEventListener('keyup', handler);
  // For contenteditable
  const observer = new MutationObserver(handler);
  observer.observe(el, { characterData: true, childList: true, subtree: true });
}

function init() {
  const platform = getPlatform();
  if (!platform) return;

  // Load saved plan tier
  if (typeof chrome !== 'undefined' && chrome.storage) {
    chrome.storage.sync.get(['planTier'], (res) => {
      if (res.planTier) planTier = res.planTier;
    });
    // Listen for plan changes from popup
    chrome.runtime.onMessage.addListener((msg) => {
      if (msg.type === 'PLAN_CHANGE') {
        planTier = msg.plan;
        runAnalysis(lastText);
      }
    });
  }

  panel = window.TokenWiseOverlay.buildPanel(platform.name);

  // Try to find prompt input, retry if not found yet (SPA page loads)
  let attempts = 0;
  const findAndAttach = () => {
    const el = findPromptInput(platform.selectors);
    if (el) {
      attachListener(el);
    } else if (attempts++ < 20) {
      setTimeout(findAndAttach, 500);
    }
  };
  findAndAttach();

  // Re-scan on navigation (SPAs like ChatGPT navigate without page reload)
  let lastUrl = location.href;
  new MutationObserver(() => {
    if (location.href !== lastUrl) {
      lastUrl = location.href;
      lastText = '';
      setTimeout(findAndAttach, 800);
    }
  }).observe(document.body, { childList: true, subtree: true });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', init);
} else {
  init();
}
