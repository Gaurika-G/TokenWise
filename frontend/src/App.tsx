import React, { useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Cpu, Github, Zap } from 'lucide-react';
import { PromptInput } from './components/PromptInput';
import { ModelCard } from './components/ModelCard';
import { TokenDashboard } from './components/TokenDashboard';
import { PlanSelector } from './components/PlanSelector';
import { ClassificationBadge } from './components/ClassificationBadge';
import { ComplexityMeter } from './components/ComplexityMeter';
import { useModelRouter } from './hooks/useModelRouter';
import type { PlanTier } from './types';

export default function App() {
  const [prompt, setPrompt] = useState('');
  const [planTier, setPlanTier] = useState<PlanTier>('free');
  const [tokensUsed] = useState(250_000);

  const { result, loading, error, analyze } = useModelRouter(planTier, tokensUsed);

  const handlePromptChange = (v: string) => {
    setPrompt(v);
    analyze(v);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-violet-50/30 to-slate-50">
      {/* Header */}
      <header className="sticky top-0 z-50 border-b border-gray-200/80 bg-white/80 backdrop-blur-xl">
        <div className="max-w-6xl mx-auto px-4 h-14 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 bg-gradient-to-br from-violet-600 to-purple-700 rounded-xl flex items-center justify-center shadow-sm">
              <Cpu size={16} className="text-white" />
            </div>
            <div>
              <span className="font-bold text-gray-900 text-base">TokenWise</span>
              <span className="ml-2 text-xs text-gray-400 hidden sm:inline">AI Model Router</span>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <PlanSelector value={planTier} onChange={p => { setPlanTier(p); if (prompt) analyze(prompt); }} />
            <div className="flex items-center gap-1 px-3 py-1.5 bg-gray-50 rounded-xl border border-gray-200 text-xs text-gray-500">
              <Zap size={11} className="text-violet-500" />
              <span className="hidden sm:inline">Live routing</span>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-8">
        {/* Hero */}
        <div className="text-center mb-8">
          <motion.h1
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="text-3xl sm:text-4xl font-bold text-gray-900 mb-3"
          >
            Know which AI model to use
            <span className="bg-gradient-to-r from-violet-600 to-purple-600 bg-clip-text text-transparent"> before you send.</span>
          </motion.h1>
          <motion.p
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.1 }}
            className="text-gray-500 text-base max-w-xl mx-auto"
          >
            Paste your prompt below — TokenWise instantly classifies your task, estimates token usage, and recommends the best model from Claude, GPT, and Gemini.
          </motion.p>
        </div>

        {/* Prompt Box */}
        <div className="mb-6">
          <PromptInput
            value={prompt}
            onChange={handlePromptChange}
            loading={loading}
            hasResult={!!result}
          />
        </div>

        {/* Error state */}
        <AnimatePresence>
          {error && (
            <motion.div
              initial={{ opacity: 0, y: -8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="mb-6 p-4 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700 flex items-center gap-2"
            >
              <span>⚠️</span> {error}
            </motion.div>
          )}
        </AnimatePresence>

        {/* Results */}
        <AnimatePresence>
          {result && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="space-y-6"
            >
              {/* Classification row */}
              <div className="flex flex-wrap items-center gap-3 bg-white rounded-2xl border border-gray-200 shadow-sm px-5 py-3.5">
                <span className="text-xs font-medium text-gray-400 uppercase tracking-wide">Detected:</span>
                <ClassificationBadge taskType={result.task_type} confidence={result.classification_confidence} />
                {result.secondary_tasks.slice(0, 2).map(t => (
                  <span key={t} className="px-2.5 py-1 bg-gray-50 border border-gray-200 text-gray-500 rounded-full text-xs capitalize">
                    {t.replace(/_/g, ' ')}
                  </span>
                ))}
                <span className="ml-auto text-xs text-gray-400 italic">{result.classification_reasoning}</span>
              </div>

              {/* Complexity + budget row */}
              <div className="bg-white rounded-2xl border border-gray-200 shadow-sm px-5 py-4">
                <ComplexityMeter score={result.complexity_score} />
              </div>

              {/* Main 2-col layout */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
                {/* Left: model cards */}
                <div className="lg:col-span-2 space-y-4">
                  <ModelCard model={result.primary} variant="primary" index={0} />

                  {(result.cheaper_alternative || result.best_quality_alternative) && (
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      {result.cheaper_alternative && result.cheaper_alternative.model_id !== result.primary.model_id && (
                        <ModelCard model={result.cheaper_alternative} variant="cheaper" index={1} />
                      )}
                      {result.best_quality_alternative && result.best_quality_alternative.model_id !== result.primary.model_id && (
                        <ModelCard model={result.best_quality_alternative} variant="quality" index={2} />
                      )}
                    </div>
                  )}
                </div>

                {/* Right: token dashboard */}
                <div className="lg:col-span-1">
                  <TokenDashboard data={result} />
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Empty state */}
        {!result && !loading && !error && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-center py-16"
          >
            <div className="w-16 h-16 mx-auto mb-4 bg-violet-50 rounded-2xl flex items-center justify-center border border-violet-100">
              <Cpu size={28} className="text-violet-400" />
            </div>
            <p className="text-gray-400 text-sm">Type your prompt above to get instant model recommendations</p>
            <div className="flex items-center justify-center gap-6 mt-6 text-xs text-gray-300">
              <span>Claude Haiku / Sonnet / Opus</span>
              <span>·</span>
              <span>GPT-4o / GPT-4.5</span>
              <span>·</span>
              <span>Gemini Flash / Pro / Ultra</span>
            </div>
          </motion.div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-100 mt-16 py-6">
        <div className="max-w-6xl mx-auto px-4 flex items-center justify-between text-xs text-gray-400">
          <span>TokenWise — AI Model Router MVP</span>
          <a href="https://github.com/Gaurika-G/TokenWise" className="flex items-center gap-1 hover:text-gray-600 transition-colors">
            <Github size={13} />
            Gaurika-G/TokenWise
          </a>
        </div>
      </footer>
    </div>
  );
}
