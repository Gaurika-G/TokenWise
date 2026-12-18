// TokenWise — Task Classifier (JS port of Python rule-based classifier)
// No external dependencies — runs entirely in the browser.

const PATTERNS = {
  coding: [
    /\b(code|function|class|implement|debug|fix bug|refactor|write a|build a|create a)\b/i,
    /\b(python|javascript|typescript|java|golang|rust|c\+\+|sql|html|css|bash|shell|react|vue|node)\b/i,
    /\b(algorithm|data structure|api|endpoint|database|async|loop|array|list|dict|object|variable)\b/i,
    /```|def |class |import |const |let |var |fn |func |=>|\bif\s*\(|\bfor\s*\(/,
  ],
  reasoning: [
    /\b(why|how does|explain|analyze|analyse|compare|evaluate|assess|reason|logic|prove|think)\b/i,
    /\b(cause|effect|relationship|correlation|implication|consequence|because|therefore)\b/i,
    /\b(step by step|think through|break down|walk me through|help me understand)\b/i,
  ],
  writing: [
    /\b(write|draft|compose|essay|article|blog|email|letter|report|document|memo|post)\b/i,
    /\b(paragraph|section|introduction|conclusion|thesis|argument|narrative|tone|style)\b/i,
    /\b(professional|formal|informal|audience|persuasive|descriptive)\b/i,
  ],
  summarization: [
    /\b(summarize|summarise|summary|tldr|tl;dr|brief|overview|key points|highlights|condensed)\b/i,
    /\b(main idea|gist|abstract|synopsis|recap|digest|short version)\b/i,
  ],
  creative: [
    /\b(story|poem|creative|fictional|imagine|fantasy|narrative|character|plot|fiction)\b/i,
    /\b(metaphor|analogy|brainstorm|ideas|generate|novel|innovative|invent|roleplay)\b/i,
  ],
  translation: [
    /\b(translate|translation|in (french|spanish|german|chinese|japanese|arabic|hindi|korean|portuguese|italian))\b/i,
    /\b(convert to|change to) (english|french|spanish|german)\b/i,
  ],
  analysis: [
    /\b(analyze|analyse|analysis|evaluate|assess|review|audit|examine|investigate)\b/i,
    /\b(pros and cons|advantages|disadvantages|tradeoffs|compare|contrast)\b/i,
    /\b(data|metrics|statistics|trends|patterns|insights|findings)\b/i,
  ],
};

function countMatches(text, patterns) {
  return patterns.reduce((n, p) => n + (p.test(text) ? 1 : 0), 0);
}

function estimateComplexity(prompt) {
  const words = prompt.trim().split(/\s+/).length;
  let score = 0;
  if (words > 200) score += 0.3;
  else if (words > 100) score += 0.2;
  else if (words > 50) score += 0.1;

  const connectors = (prompt.match(/\b(and|also|additionally|furthermore|moreover|however)\b/gi) || []).length;
  score += Math.min(0.3, connectors * 0.1);

  const techTerms = (prompt.match(/\b(algorithm|architecture|optimization|performance|scalable|distributed|concurrent|async|microservice|kubernetes)\b/gi) || []).length;
  score += Math.min(0.2, techTerms * 0.05);

  return Math.min(1.0, score);
}

function classify(prompt) {
  const scores = {};
  for (const [task, patterns] of Object.entries(PATTERNS)) {
    scores[task] = countMatches(prompt, patterns);
  }

  const words = prompt.trim().split(/\s+/).length;
  if (words < 12 && Math.max(...Object.values(scores)) <= 1) {
    scores.simple_qa = 3;
  }

  const sorted = Object.entries(scores).sort((a, b) => b[1] - a[1]);
  const primary = sorted[0][1] > 0 ? sorted[0][0] : 'simple_qa';
  const maxScore = sorted[0][1];
  const confidence = Math.min(0.95, 0.4 + maxScore * 0.15);
  const secondary = sorted.slice(1, 3).filter(([, s]) => s > 0).map(([t]) => t);
  const complexity = estimateComplexity(prompt);

  return { primary, secondary, confidence, complexity, words };
}

window.TokenWiseClassifier = { classify };
