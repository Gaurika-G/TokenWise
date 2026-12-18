// TokenWise — Model Router + Token Estimator + Pricing Engine (pure JS)

const MODELS = {
  'claude-haiku-3-5':  { name: 'Claude Haiku 3.5',  provider: 'Anthropic', tier: 1, speed: 'fast',      inputPer1M: 0.80,  outputPer1M: 4.00,   ctx: 200000,  strengths: ['summarization','simple_qa','classification','quick_tasks'] },
  'claude-sonnet-4':   { name: 'Claude Sonnet 4',    provider: 'Anthropic', tier: 2, speed: 'medium',    inputPer1M: 3.00,  outputPer1M: 15.00,  ctx: 200000,  strengths: ['coding','reasoning','writing','analysis','complex_tasks'] },
  'claude-opus-4':     { name: 'Claude Opus 4',      provider: 'Anthropic', tier: 3, speed: 'slow',      inputPer1M: 15.00, outputPer1M: 75.00,  ctx: 200000,  strengths: ['complex_reasoning','research','long_context','creative','agentic'] },
  'gpt-4o-mini':       { name: 'GPT-4o mini',        provider: 'OpenAI',    tier: 1, speed: 'fast',      inputPer1M: 0.15,  outputPer1M: 0.60,   ctx: 128000,  strengths: ['summarization','simple_qa','classification','quick_tasks'] },
  'gpt-4o':            { name: 'GPT-4o',             provider: 'OpenAI',    tier: 2, speed: 'medium',    inputPer1M: 2.50,  outputPer1M: 10.00,  ctx: 128000,  strengths: ['coding','vision','analysis','reasoning','complex_tasks'] },
  'gpt-4-5':           { name: 'GPT-4.5',            provider: 'OpenAI',    tier: 3, speed: 'slow',      inputPer1M: 75.00, outputPer1M: 150.00, ctx: 128000,  strengths: ['complex_reasoning','creative','research','agentic'] },
  'gemini-flash-2-0':  { name: 'Gemini Flash 2.0',   provider: 'Google',    tier: 1, speed: 'very_fast', inputPer1M: 0.10,  outputPer1M: 0.40,   ctx: 1000000, strengths: ['summarization','long_context','quick_tasks','classification'] },
  'gemini-pro-2-0':    { name: 'Gemini Pro 2.0',     provider: 'Google',    tier: 2, speed: 'medium',    inputPer1M: 1.25,  outputPer1M: 5.00,   ctx: 2000000, strengths: ['long_context','analysis','coding','reasoning','multimodal'] },
  'gemini-ultra-2-0':  { name: 'Gemini Ultra 2.0',   provider: 'Google',    tier: 3, speed: 'slow',      inputPer1M: 10.00, outputPer1M: 30.00,  ctx: 2000000, strengths: ['complex_reasoning','research','long_context','creative','multimodal'] },
};

const PLAN_TIERS = { free: [1], pro: [1,2], enterprise: [1,2,3] };

const TASK_QUALITY = {
  coding: 2, reasoning: 2, writing: 2, summarization: 1,
  long_context: 1, creative: 2, simple_qa: 1, analysis: 2,
  classification: 1, translation: 1,
};

const SPEED_PRIORITY_TASKS = new Set(['simple_qa','classification','summarization']);
const SPEED_SCORES = { very_fast: 3, fast: 2, medium: 1, slow: 0 };

const OUTPUT_MULT = {
  summarization:  [0.1, 0.4],
  simple_qa:      [0.2, 0.8],
  translation:    [0.8, 1.2],
  reasoning:      [0.8, 2.5],
  analysis:       [0.8, 2.5],
  classification: [0.05, 0.2],
  coding:         [0.5, 3.0],
  writing:        [1.5, 4.0],
  creative:       [1.5, 5.0],
  long_context:   [0.2, 0.8],
};

// ~4 chars per token (approximation — tiktoken unavailable in browser)
function countTokens(text) {
  return Math.max(1, Math.ceil(text.length / 4));
}

function estimateTokens(prompt, task, complexity) {
  const inputTokens = countTokens(prompt);
  const [lowMult, highMult] = OUTPUT_MULT[task] || [0.5, 2.0];
  const factor = 1.0 + complexity * 0.8;
  const outLow  = Math.max(20, Math.floor(inputTokens * lowMult  * factor));
  const outHigh = Math.max(outLow * 2, Math.ceil(inputTokens * highMult * factor));
  return { inputTokens, outLow, outHigh, totalLow: inputTokens + outLow, totalHigh: inputTokens + outHigh };
}

function calcCost(inputT, outputT, model) {
  return (inputT * model.inputPer1M + outputT * model.outputPer1M) / 1_000_000;
}

function formatCost(c) {
  if (c < 0.0001) return '< $0.0001';
  if (c < 0.01)   return '$' + c.toFixed(4);
  if (c < 1)      return '$' + c.toFixed(3);
  return '$' + c.toFixed(2);
}

function scoreModel(modelId, model, task, complexity, words, planTier) {
  const allowedTiers = PLAN_TIERS[planTier] || PLAN_TIERS.free;
  if (!allowedTiers.includes(model.tier)) return -Infinity;

  let score = 0;
  const neededQuality = Math.min(
    Math.max(...allowedTiers),
    (TASK_QUALITY[task] || 1) + (complexity > 0.7 ? 1 : 0)
  );

  score -= Math.abs(model.tier - neededQuality) * 3;
  if (model.strengths.includes(task)) score += 3;

  if (SPEED_PRIORITY_TASKS.has(task)) {
    score += SPEED_SCORES[model.speed] || 0;
  }

  if (words > 300) {
    if (model.ctx >= 1_000_000) score += 2;
    else if (model.ctx >= 200_000) score += 1;
  }

  return score;
}

function route(prompt, planTier = 'free') {
  const { primary, secondary, confidence, complexity, words } = window.TokenWiseClassifier.classify(prompt);
  const tokens = estimateTokens(prompt, primary, complexity);

  const scored = Object.entries(MODELS)
    .map(([id, m]) => ({ id, model: m, score: scoreModel(id, m, primary, complexity, words, planTier) }))
    .filter(x => x.score > -Infinity)
    .sort((a, b) => b.score - a.score);

  if (!scored.length) return null;

  const primaryRec = scored[0];
  const midInput  = tokens.inputTokens;
  const midOutput = Math.round((tokens.outLow + tokens.outHigh) / 2);

  function makeRec(item) {
    const m = item.model;
    const costMid  = calcCost(midInput, midOutput, m);
    const costLow  = calcCost(tokens.inputTokens, tokens.outLow, m);
    const costHigh = calcCost(tokens.inputTokens, tokens.outHigh, m);
    return {
      id: item.id,
      name: m.name,
      provider: m.provider,
      tier: m.tier,
      speed: m.speed,
      costMid, costLow, costHigh,
      costDisplay: formatCost(costMid),
      costRange: `${formatCost(costLow)} – ${formatCost(costHigh)}`,
    };
  }

  const allowedTiers = PLAN_TIERS[planTier] || PLAN_TIERS.free;
  const others = scored.slice(1);

  // Cheapest: lowest (input+output) price
  const cheapest = [...Object.entries(MODELS)]
    .filter(([id, m]) => allowedTiers.includes(m.tier) && id !== primaryRec.id)
    .sort(([,a],[,b]) => (a.inputPer1M + a.outputPer1M) - (b.inputPer1M + b.outputPer1M))[0];

  // Best quality: highest tier available, not primary
  const bestQuality = [...Object.entries(MODELS)]
    .filter(([id, m]) => allowedTiers.includes(m.tier) && id !== primaryRec.id)
    .sort(([,a],[,b]) => b.tier - a.tier)[0];

  return {
    primary: makeRec(primaryRec),
    cheaper: cheapest ? makeRec({ id: cheapest[0], model: cheapest[1], score: 0 }) : null,
    bestQuality: bestQuality ? makeRec({ id: bestQuality[0], model: bestQuality[1], score: 0 }) : null,
    task: primary,
    taskSecondary: secondary,
    confidence,
    complexity,
    tokens,
    plan: planTier,
  };
}

window.TokenWiseRouter = { route, MODELS };
