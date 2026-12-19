<div align="center">

# ⬡ TokenWise

### Know which AI model to use — before you hit send.

**Real-time model routing, token estimation, and cost forecasting**  
**for Claude, ChatGPT, and Gemini — right inside the chat window.**

[![MIT License](https://img.shields.io/badge/license-MIT-7c3aed?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11+-3776ab?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![React](https://img.shields.io/badge/React-18-61dafb?style=flat-square&logo=react&logoColor=black)](https://react.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Chrome Extension](https://img.shields.io/badge/Chrome-Extension-4285f4?style=flat-square&logo=google-chrome&logoColor=white)](#-browser-extension)
[![GitHub stars](https://img.shields.io/github/stars/Gaurika-G/TokenWise?style=flat-square&color=f59e0b)](https://github.com/Gaurika-G/TokenWise/stargazers)

---

*Ever wondered if you're wasting money on GPT-4o for a prompt that GPT-4o mini handles just as well?  
Or using a cheap model for something that really needs Claude Opus?*  
**TokenWise solves that — in real time, as you type.**

<br/>

![TokenWise Demo](docs/demo.gif)

</div>

---

## 📸 Screenshots

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshot-full-results.jpg" alt="Full results view — task classification, model recommendations, and token dashboard" />
      <br/><sub><b>Full results — task classified, 3 model picks, token breakdown</b></sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshot-model-cards-full.jpg" alt="Model cards — Recommended (Claude Haiku), Most Affordable (Gemini Flash), Best Quality (GPT-4o mini)" />
      <br/><sub><b>Model cards with cost estimates and capability tags</b></sub>
    </td>
  </tr>
</table>

---

## ✨ What it does

You type a prompt. TokenWise immediately:

1. **Classifies your task** — coding, reasoning, writing, summarization, creative, analysis, translation, or simple Q&A
2. **Counts your tokens** — exact input count via `tiktoken`, estimated output range based on task type
3. **Scores every model** — quality match × task strength × speed × context window, filtered by your plan tier
4. **Shows you three options** — the best overall pick, the cheapest alternative, and the highest-quality option
5. **Estimates your cost** — per request, as a low/mid/high range

All of this happens in **under 50ms**, with zero AI API calls. It's pure math and pattern matching — fast, explainable, and free to run.

---

## 🖥️ Browser Extension — works inside any AI chat

The killer feature: a floating panel that **lives inside ChatGPT, Claude, and Gemini** as you type.

```
╭────────────────────────────────────╮
│ ⬡ TokenWise              [Claude] ✕│
├────────────────────────────────────┤
│  💻 coding              85% sure   │
│  Complexity  ████░░░░  Moderate    │
│                                    │
│  ⭐ Recommended                    │
│  Claude Sonnet 4         $0.0004   │
│  Anthropic         $0.0001–$0.0008 │
│                                    │
│  💚 Cheaper          🏆 Best       │
│  Gemini Flash 2.0    GPT-4o        │
│  $0.00002            $0.0003       │
├────────────────────────────────────┤
│  27 input  │ 14–85 output │ 112 total│
╰────────────────────────────────────╯
```

No backend. No API keys. It runs entirely in the browser — install it and forget it.

**Supported platforms:**
| Platform | Status |
|----------|--------|
| 🤖 ChatGPT (`chat.openai.com`) | ✅ Supported |
| ⬡ Claude (`claude.ai`) | ✅ Supported |
| ◈ Gemini (`gemini.google.com`) | ✅ Supported |

---

## 🚀 Quick Start

### Option A — Browser Extension (recommended)

1. Clone the repo
2. Open `chrome://extensions/` in Chrome, Edge, or Brave
3. Enable **Developer Mode** (top right toggle)
4. Click **"Load unpacked"** → select the `extension/` folder
5. Open any AI chat and start typing

That's it. The panel appears automatically.

### Option B — Web App

```bash
# Terminal 1 — Backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
# → http://localhost:8000

# Terminal 2 — Frontend
cd frontend
npm install
npm run dev
# → http://localhost:3000
```

---

## 🧠 How it actually works

TokenWise is **not an AI**. It uses rule-based logic and math — which makes it instant, transparent, and free.

### Step 1 — Task Classification

Your prompt gets scanned against keyword pattern lists for each task type:

```python
CODING_PATTERNS  = ["python", "function", "debug", "implement", "class", "```"]
WRITING_PATTERNS = ["write", "essay", "draft", "article", "email"]
REASONING_PATTERNS = ["why", "explain", "analyze", "how does", "compare"]
# ... and 5 more task types
```

Whichever list gets the most matches wins. A complexity score (0→1) is calculated from prompt length, connector words, and technical jargon.

### Step 2 — Token Estimation

```
input_tokens  = tiktoken.encode(prompt)  ← exact
output_tokens = input_tokens × multiplier × (1 + complexity × 0.8)  ← estimated range
```

Each task type has a calibrated output multiplier (summarization = 0.1–0.4×, creative writing = 1.5–5×).

### Step 3 — Model Scoring

Every model gets a score:

```
score = quality_match (+3/-3/-6)
      + task_strength (+3 if task in model's strength list)
      + speed_bonus   (+0 to +3, only for quick tasks)
      + context_bonus (+2 if model has 1M+ context window)
```

The highest-scoring model that your plan tier allows wins.

### Step 4 — Cost Calculation

```
cost = (input_tokens × input_$/1M / 1,000,000)
     + (output_tokens × output_$/1M / 1,000,000)
```

Returned as three values: low / mid / high.

---

## 📊 Supported Models

| Model | Provider | Input $/1M | Output $/1M | Tier | Speed |
|-------|----------|-----------|------------|------|-------|
| Gemini Flash 2.0 | Google | $0.10 | $0.40 | 1 | ⚡ Very Fast |
| GPT-4o mini | OpenAI | $0.15 | $0.60 | 1 | ⚡ Fast |
| Claude Haiku 3.5 | Anthropic | $0.80 | $4.00 | 1 | ⚡ Fast |
| Gemini Pro 2.0 | Google | $1.25 | $5.00 | 2 | Medium |
| GPT-4o | OpenAI | $2.50 | $10.00 | 2 | Medium |
| Claude Sonnet 4 | Anthropic | $3.00 | $15.00 | 2 | Medium |
| Gemini Ultra 2.0 | Google | $10.00 | $30.00 | 3 | Slow |
| Claude Opus 4 | Anthropic | $15.00 | $75.00 | 3 | Slow |
| GPT-4.5 | OpenAI | $75.00 | $150.00 | 3 | Slow |

> Pricing lives in `backend/app/config/models.yaml` — update it without touching any code.

---

## 🏗️ Architecture

```
TokenWise/
│
├── extension/                 ← Chrome/Edge/Brave Extension (zero backend)
│   ├── manifest.json
│   ├── content/
│   │   ├── classifier.js      ← JS port of the task classifier
│   │   ├── router.js          ← scoring engine + pricing (pure JS)
│   │   ├── overlay.js         ← floating UI renderer
│   │   └── content.js         ← platform detector + input watcher
│   └── popup/                 ← plan selector UI
│
├── backend/                   ← FastAPI Python API
│   └── app/
│       ├── config/
│       │   ├── models.yaml    ← all model pricing + metadata
│       │   └── plans.yaml     ← Free / Pro / Enterprise limits
│       ├── router/
│       │   ├── task_classifier.py   ← regex pattern matching
│       │   └── model_router.py      ← scoring engine
│       ├── estimator/
│       │   └── token_estimator.py   ← tiktoken + output multipliers
│       ├── pricing/
│       │   └── pricing_engine.py    ← cost formula
│       └── main.py            ← /api/analyze endpoint
│
└── frontend/                  ← React + Vite + Tailwind web app
    └── src/
        ├── hooks/useModelRouter.ts  ← 400ms debounced fetch
        └── components/              ← ModelCard, TokenDashboard, etc.
```

The classifier implements a `TaskClassifierProtocol` — swap in an ML model by implementing one method. Everything else stays the same.

---

## 🔌 API

The backend exposes a simple REST API you can call from your own code:

```bash
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Write a Python function to reverse a linked list",
    "plan_tier": "pro",
    "tokens_used_this_month": 500000
  }'
```

```json
{
  "primary": {
    "model_id": "claude-sonnet-4",
    "display_name": "Claude Sonnet 4",
    "provider": "Anthropic",
    "cost_estimate": { "display_mid": "$0.0004" }
  },
  "task_type": "coding",
  "classification_confidence": 0.85,
  "token_estimate": { "total_low": 47, "total_high": 117 },
  "tokens_remaining": 9500000
}
```

**Endpoints:**
- `POST /api/analyze` — full analysis
- `GET /api/models` — all models + pricing
- `GET /api/plans` — plan tier definitions
- `GET /api/health` — health check

---

## 🗺️ Roadmap

- [ ] Publish to Chrome Web Store
- [ ] Firefox (Manifest v2) support
- [ ] Session cost tracker — "you've spent $0.12 this session"
- [ ] Real tiktoken via WebAssembly (exact browser token counts)
- [ ] Detect which model the user has selected in ChatGPT/Claude and warn if suboptimal
- [ ] VS Code extension (works inside GitHub Copilot / Continue.dev)
- [ ] ML-based classifier (fine-tuned on labeled prompts)
- [ ] Team dashboard + shared budget tracking

---

## 🛠️ Tech Stack

**Extension:** Vanilla JavaScript (ES2020), Chrome MV3, CSS custom properties  
**Backend:** Python 3.11+, FastAPI, Pydantic v2, tiktoken, PyYAML  
**Frontend:** React 18, TypeScript, Vite, Tailwind CSS, Framer Motion  
**Deployment:** Docker + docker-compose included

---

## 📄 License

MIT — do whatever you want with it.

---

<div align="center">

Built by [Gaurika](https://github.com/Gaurika-G) · [TokenWise on GitHub](https://github.com/Gaurika-G/TokenWise)

*If this saved you money on API bills, give it a ⭐*

</div>
