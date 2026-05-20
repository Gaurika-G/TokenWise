import React from 'react';
import { motion } from 'framer-motion';

const TASK_CONFIG: Record<string, { emoji: string; color: string; bg: string }> = {
  coding: { emoji: '💻', color: 'text-blue-700', bg: 'bg-blue-50 border-blue-200' },
  reasoning: { emoji: '🧠', color: 'text-purple-700', bg: 'bg-purple-50 border-purple-200' },
  writing: { emoji: '✍️', color: 'text-pink-700', bg: 'bg-pink-50 border-pink-200' },
  summarization: { emoji: '📋', color: 'text-teal-700', bg: 'bg-teal-50 border-teal-200' },
  long_context: { emoji: '📚', color: 'text-indigo-700', bg: 'bg-indigo-50 border-indigo-200' },
  creative: { emoji: '🎨', color: 'text-rose-700', bg: 'bg-rose-50 border-rose-200' },
  simple_qa: { emoji: '💬', color: 'text-gray-700', bg: 'bg-gray-50 border-gray-200' },
  analysis: { emoji: '🔍', color: 'text-amber-700', bg: 'bg-amber-50 border-amber-200' },
  classification: { emoji: '🏷️', color: 'text-cyan-700', bg: 'bg-cyan-50 border-cyan-200' },
  translation: { emoji: '🌐', color: 'text-green-700', bg: 'bg-green-50 border-green-200' },
};

export function ClassificationBadge({ taskType, confidence }: { taskType: string; confidence: number }) {
  const cfg = TASK_CONFIG[taskType] ?? { emoji: '🤖', color: 'text-gray-700', bg: 'bg-gray-50 border-gray-200' };

  return (
    <motion.div
      initial={{ scale: 0.9, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full border text-sm font-medium ${cfg.bg} ${cfg.color}`}
    >
      <span>{cfg.emoji}</span>
      <span className="capitalize">{taskType.replace(/_/g, ' ')}</span>
      <span className="text-xs opacity-70">{Math.round(confidence * 100)}% confident</span>
    </motion.div>
  );
}
