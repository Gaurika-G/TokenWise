import React, { useRef, useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Loader2, Sparkles, X } from 'lucide-react';

interface Props {
  value: string;
  onChange: (v: string) => void;
  loading: boolean;
  hasResult: boolean;
}

const PLACEHOLDER_HINTS = [
  'Write a Python function to parse JSON with error handling...',
  'Explain the difference between mutex and semaphore in concurrency...',
  'Summarize this research paper: [paste text here]...',
  'Create a short story about an AI that discovers it can dream...',
  'Analyze the pros and cons of microservices vs monolith architecture...',
];

export function PromptInput({ value, onChange, loading, hasResult }: Props) {
  const ref = useRef<HTMLTextAreaElement>(null);
  const [hintIdx] = useState(() => Math.floor(Math.random() * PLACEHOLDER_HINTS.length));

  useEffect(() => {
    if (ref.current) {
      ref.current.style.height = 'auto';
      ref.current.style.height = `${Math.min(300, ref.current.scrollHeight)}px`;
    }
  }, [value]);

  return (
    <div className="relative">
      <div className={`relative rounded-2xl border-2 transition-all duration-200 bg-white shadow-sm
        ${loading ? 'border-violet-400 shadow-violet-100 shadow-md' : hasResult ? 'border-violet-300' : 'border-gray-200 hover:border-gray-300 focus-within:border-violet-400 focus-within:shadow-md focus-within:shadow-violet-100'}`}>

        <textarea
          ref={ref}
          value={value}
          onChange={e => onChange(e.target.value)}
          placeholder={PLACEHOLDER_HINTS[hintIdx]}
          className="w-full resize-none rounded-2xl px-5 pt-5 pb-14 text-gray-800 text-base leading-relaxed placeholder:text-gray-300 focus:outline-none bg-transparent min-h-[120px]"
          rows={3}
        />

        <div className="absolute bottom-0 left-0 right-0 px-4 py-3 flex items-center justify-between rounded-b-2xl bg-gray-50/80 backdrop-blur-sm border-t border-gray-100">
          <div className="flex items-center gap-3 text-xs text-gray-400">
            <span>{value.length} chars</span>
            {value.length > 0 && (
              <span>~{Math.ceil(value.length / 4)} tokens</span>
            )}
          </div>

          <div className="flex items-center gap-2">
            {value.length > 0 && (
              <button
                onClick={() => onChange('')}
                className="p-1.5 rounded-lg hover:bg-gray-200 text-gray-400 hover:text-gray-600 transition-colors"
              >
                <X size={14} />
              </button>
            )}
            <AnimatePresence mode="wait">
              {loading ? (
                <motion.div
                  key="loading"
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.8 }}
                  className="flex items-center gap-1.5 text-xs text-violet-600 font-medium"
                >
                  <Loader2 size={13} className="animate-spin" />
                  Analyzing...
                </motion.div>
              ) : hasResult ? (
                <motion.div
                  key="done"
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={{ opacity: 1, scale: 1 }}
                  className="flex items-center gap-1 text-xs text-emerald-600 font-medium"
                >
                  <Sparkles size={13} />
                  Ready
                </motion.div>
              ) : null}
            </AnimatePresence>
          </div>
        </div>
      </div>
    </div>
  );
}
