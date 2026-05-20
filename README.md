# TokenWise — AI Model Router + Token Advisor

> Know which AI model to use before you send. Real-time routing, token estimation, and cost forecasting for Claude, GPT, and Gemini.

## Quick Start

### Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000

## Architecture

```
TokenWise/
├── backend/
│   ├── app/
│   │   ├── config/          # models.yaml, plans.yaml
│   │   ├── router/          # task_classifier, model_router
│   │   ├── estimator/       # token_estimator
│   │   ├── pricing/         # pricing_engine
│   │   └── main.py          # FastAPI app
│   └── requirements.txt
└── frontend/
    └── src/
        ├── components/      # UI components
        ├── hooks/           # useModelRouter (debounced API)
        ├── types/           # TypeScript types
        └── App.tsx
```

## Features
- Real-time prompt classification (coding, reasoning, writing, summarization, etc.)
- Token usage estimation with input/output ranges
- Multi-model routing: Claude Haiku/Sonnet/Opus, GPT-4o mini/4o/4.5, Gemini Flash/Pro/Ultra
- Plan tiers: Free / Pro / Enterprise with budget tracking
- Cost estimation per model
- Modular — swap rule-based classifier for ML model via `TaskClassifierProtocol`
