// TokenWise Overlay — builds and updates the floating panel UI

const TASK_EMOJI = {
  coding: '💻', reasoning: '🧠', writing: '✍️', summarization: '📋',
  creative: '🎨', analysis: '🔍', translation: '🌐', simple_qa: '💬',
  long_context: '📚', classification: '🏷️',
};

const COMPLEXITY_LABELS = [
  [0.3,  'Simple',       '#059669'],
  [0.6,  'Moderate',     '#d97706'],
  [0.85, 'Complex',      '#ea580c'],
  [1.0,  'Very Complex', '#dc2626'],
];

const PROVIDER_COLORS = {
  Anthropic: '#e27347',
  OpenAI:    '#10a37f',
  Google:    '#4285f4',
};

function fmtTokens(n) {
  if (n >= 1000) return (n / 1000).toFixed(1) + 'K';
  return String(n);
}

function complexityInfo(score) {
  for (const [thresh, label, color] of COMPLEXITY_LABELS) {
    if (score <= thresh) return { label, color };
  }
  return { label: 'Very Complex', color: '#dc2626' };
}

function providerColor(name) {
  return PROVIDER_COLORS[name] || '#7c3aed';
}

function buildPanel(platformName) {
  // Toggle button (minimized state)
  const toggle = document.createElement('button');
  toggle.id = 'tokenwise-toggle';
  toggle.innerHTML = '⬡';
  toggle.title = 'TokenWise';
  document.body.appendChild(toggle);

  // Main panel
  const panel = document.createElement('div');
  panel.id = 'tokenwise-panel';
  panel.className = 'tw-hidden';
  panel.innerHTML = `
    <div class="tw-card">
      <div class="tw-header">
        <div class="tw-header-left">
          <span class="tw-logo">⬡</span>
          <span class="tw-header-title">TokenWise</span>
        </div>
        <div class="tw-header-right">
          <span class="tw-platform-badge">${platformName}</span>
          <button class="tw-close" id="tw-close-btn">✕</button>
        </div>
      </div>
      <div class="tw-body" id="tw-body">
        <p class="tw-muted">Start typing to see recommendations…</p>
      </div>
    </div>
  `;
  document.body.appendChild(panel);

  toggle.addEventListener('click', () => {
    panel.classList.remove('tw-hidden');
    panel.classList.add('tw-visible');
    toggle.classList.add('tw-panel-open');
  });

  panel.querySelector('#tw-close-btn').addEventListener('click', () => {
    panel.classList.remove('tw-visible');
    panel.classList.add('tw-hidden');
    toggle.classList.remove('tw-panel-open');
  });

  return panel;
}

function renderResult(result) {
  const { primary, cheaper, bestQuality, task, confidence, complexity, tokens } = result;
  const ci = complexityInfo(complexity);
  const pct = Math.round(complexity * 100);

  const cheaperDiff = cheaper && cheaper.id !== primary.id;
  const qualityDiff = bestQuality && bestQuality.id !== primary.id;

  return `
    <div class="tw-task-row">
      <span class="tw-task-badge">
        ${TASK_EMOJI[task] || '🤖'} ${task.replace(/_/g, ' ')}
      </span>
      <span class="tw-confidence">${Math.round(confidence * 100)}% sure</span>
    </div>

    <div class="tw-complexity-row">
      <span class="tw-complexity-label">Complexity</span>
      <div class="tw-complexity-bar-bg">
        <div class="tw-complexity-bar-fill" style="width:${pct}%; background:${ci.color}"></div>
      </div>
      <span class="tw-complexity-text" style="color:${ci.color}">${ci.label}</span>
    </div>

    <div class="tw-rec-label">⭐ Recommended</div>
    <div class="tw-model-row">
      <div class="tw-model-left">
        <div class="tw-model-name">${primary.name}</div>
        <div class="tw-model-provider" style="color:${providerColor(primary.provider)}">${primary.provider}</div>
      </div>
      <div class="tw-model-right">
        <div class="tw-model-cost">${primary.costDisplay}</div>
        <div class="tw-model-cost-range">${primary.costRange}</div>
      </div>
    </div>

    ${(cheaperDiff || qualityDiff) ? `
    <div class="tw-alts">
      ${cheaperDiff ? `
      <div class="tw-alt-row">
        <div class="tw-alt-label cheaper">💚 Cheaper</div>
        <div class="tw-alt-name">${cheaper.name}</div>
        <div class="tw-alt-cost">${cheaper.costDisplay}</div>
      </div>` : ''}
      ${qualityDiff ? `
      <div class="tw-alt-row">
        <div class="tw-alt-label quality">🏆 Best</div>
        <div class="tw-alt-name">${bestQuality.name}</div>
        <div class="tw-alt-cost">${bestQuality.costDisplay}</div>
      </div>` : ''}
    </div>` : ''}

    <hr class="tw-divider">

    <div class="tw-token-row">
      <div class="tw-token-cell">
        <div class="tw-token-value">${fmtTokens(tokens.inputTokens)}</div>
        <div class="tw-token-label">Input</div>
      </div>
      <div class="tw-token-cell">
        <div class="tw-token-value">${fmtTokens(tokens.outLow)}–${fmtTokens(tokens.outHigh)}</div>
        <div class="tw-token-label">Est. Output</div>
      </div>
      <div class="tw-token-cell">
        <div class="tw-token-value">${fmtTokens(tokens.totalLow)}–${fmtTokens(tokens.totalHigh)}</div>
        <div class="tw-token-label">Total Range</div>
      </div>
    </div>
  `;
}

window.TokenWiseOverlay = { buildPanel, renderResult };
