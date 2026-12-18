// TokenWise Popup — plan selector logic

const PLANS = ['free', 'pro', 'enterprise'];

function setActivePlan(plan) {
  document.querySelectorAll('.plan-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.plan === plan);
  });
}

// Load saved plan
chrome.storage.sync.get(['planTier'], (res) => {
  setActivePlan(res.planTier || 'free');
});

// Handle plan button clicks
document.querySelectorAll('.plan-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    const plan = btn.dataset.plan;
    chrome.storage.sync.set({ planTier: plan });
    setActivePlan(plan);
    // Notify active tab
    chrome.runtime.sendMessage({ type: 'PLAN_CHANGE', plan });
  });
});
