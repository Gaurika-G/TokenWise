import React from 'react';
import { motion } from 'framer-motion';
import { Coins, TrendingUp, AlertTriangle, CheckCircle2 } from 'lucide-react';
import type { AnalyzeResponse } from '../types';

function ProgressBar({ value, max, color }: { value: number; max: number; color: string }) {
  const pct = Math.min(100, (value / Math.max(max, 1)) * 100);
  return (
    <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
      <motion.div
        className={`h-full rounded-full ${color}`}
        initial={{ width: 0 }}
        animate={{ width: `${pct}%` }}
        transition={{ duration: 0.5, ease: 'easeOut' }}
      />
    </div>
  );
}

function fmt(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`;
  if (n >= 1_000) return `${(n / 1_000).toFixed(1)}K`;
  return String(n);
}

interface Props {
  data: AnalyzeResponse;
}

export function TokenDashboard({ data }: Props) {
  const { token_estimate: te, tokens_used_this_month, tokens_remaining, within_budget } = data;
  const totalBudget = tokens_used_this_month + tokens_remaining;
  const usagePct = (tokens_used_this_month / Math.max(totalBudget, 1)) * 100;

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden"
    >
      <div className="px-5 py-4 border-b border-gray-100 flex items-center gap-2">
        <Coins size={16} className="text-violet-600" />
        <h3 className="font-semibold text-gray-800 text-sm">Token & Cost Dashboard</h3>
      </div>

      <div className="p-5 space-y-5">
        {/* This prompt */}
        <div>
          <div className="flex items-center justify-between mb-1.5">
            <span className="text-xs font-medium text-gray-500 uppercase tracking-wide">This Prompt</span>
            <span className={`flex items-center gap-1 text-xs font-semibold ${within_budget ? 'text-emerald-600' : 'text-red-500'}`}>
              {within_budget ? <CheckCircle2 size={12} /> : <AlertTriangle size={12} />}
              {within_budget ? 'Within budget' : 'Exceeds budget'}
            </span>
          </div>

          <div className="grid grid-cols-3 gap-3 mb-3">
            <div className="bg-violet-50 rounded-xl p-3">
              <div className="text-lg font-bold text-violet-700">{fmt(te.input_tokens_high)}</div>
              <div className="text-xs text-violet-500 mt-0.5">Input tokens</div>
              <div className="text-xs text-violet-400">{fmt(te.input_tokens_low)}–{fmt(te.input_tokens_high)}</div>
            </div>
            <div className="bg-blue-50 rounded-xl p-3">
              <div className="text-lg font-bold text-blue-700">{fmt(te.output_tokens_high)}</div>
              <div className="text-xs text-blue-500 mt-0.5">Output tokens</div>
              <div className="text-xs text-blue-400">{fmt(te.output_tokens_low)}–{fmt(te.output_tokens_high)}</div>
            </div>
            <div className="bg-gray-50 rounded-xl p-3">
              <div className="text-lg font-bold text-gray-700">{fmt(te.total_mid)}</div>
              <div className="text-xs text-gray-500 mt-0.5">Total est.</div>
              <div className="text-xs text-gray-400">{fmt(te.total_low)}–{fmt(te.total_high)}</div>
            </div>
          </div>
        </div>

        {/* Monthly budget */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs font-medium text-gray-500 uppercase tracking-wide">Monthly Budget</span>
            <span className="text-xs text-gray-500">
              {fmt(tokens_used_this_month)} / {fmt(totalBudget)} used
            </span>
          </div>
          <ProgressBar value={tokens_used_this_month} max={totalBudget} color="bg-violet-400" />
          <div className="flex justify-between mt-1.5 text-xs text-gray-400">
            <span>{fmt(tokens_remaining)} remaining</span>
            <span>{usagePct.toFixed(1)}% used</span>
          </div>
        </div>

        {/* Cost summary for primary model */}
        <div className="bg-gradient-to-br from-violet-50 to-purple-50 rounded-xl p-4">
          <div className="flex items-center gap-2 mb-2">
            <TrendingUp size={14} className="text-violet-600" />
            <span className="text-sm font-semibold text-gray-700">Estimated Cost Range</span>
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-3xl font-bold text-violet-700">{data.primary.cost_estimate.display_mid}</span>
            <span className="text-sm text-gray-500">
              ({data.primary.cost_estimate.display_low} – {data.primary.cost_estimate.display_high})
            </span>
          </div>
          <div className="text-xs text-gray-400 mt-1">for {data.primary.display_name}</div>
        </div>
      </div>
    </motion.div>
  );
}
