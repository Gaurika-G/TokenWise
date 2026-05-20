import React from 'react';
import type { PlanTier } from '../types';

const PLANS: { id: PlanTier; label: string; tokens: string; color: string; ring: string }[] = [
  { id: 'free', label: 'Free', tokens: '1M tokens/mo', color: 'bg-gray-100 text-gray-700 border-gray-200', ring: 'ring-gray-400' },
  { id: 'pro', label: 'Pro', tokens: '10M tokens/mo', color: 'bg-violet-50 text-violet-700 border-violet-200', ring: 'ring-violet-500' },
  { id: 'enterprise', label: 'Enterprise', tokens: '100M tokens/mo', color: 'bg-amber-50 text-amber-700 border-amber-200', ring: 'ring-amber-500' },
];

interface Props {
  value: PlanTier;
  onChange: (v: PlanTier) => void;
}

export function PlanSelector({ value, onChange }: Props) {
  return (
    <div className="flex items-center gap-1.5">
      {PLANS.map(p => (
        <button
          key={p.id}
          onClick={() => onChange(p.id)}
          className={`px-3 py-1.5 rounded-xl border text-xs font-semibold transition-all duration-150
            ${value === p.id ? `${p.color} ring-2 ${p.ring} shadow-sm` : 'bg-white text-gray-500 border-gray-200 hover:border-gray-300'}`}
        >
          {p.label}
          <span className="ml-1.5 opacity-60 font-normal hidden sm:inline">{p.tokens}</span>
        </button>
      ))}
    </div>
  );
}
