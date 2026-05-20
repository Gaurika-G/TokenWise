import React from 'react';
import { motion } from 'framer-motion';

interface Props {
  score: number; // 0-1
}

export function ComplexityMeter({ score }: Props) {
  const pct = Math.round(score * 100);
  const label = score < 0.3 ? 'Simple' : score < 0.6 ? 'Moderate' : score < 0.85 ? 'Complex' : 'Very Complex';
  const color = score < 0.3 ? 'bg-emerald-400' : score < 0.6 ? 'bg-yellow-400' : score < 0.85 ? 'bg-orange-400' : 'bg-red-400';
  const textColor = score < 0.3 ? 'text-emerald-600' : score < 0.6 ? 'text-yellow-600' : score < 0.85 ? 'text-orange-600' : 'text-red-600';

  return (
    <div className="flex items-center gap-3">
      <span className="text-xs text-gray-500 w-24 shrink-0">Complexity</span>
      <div className="flex-1 h-1.5 bg-gray-100 rounded-full overflow-hidden">
        <motion.div
          className={`h-full rounded-full ${color}`}
          initial={{ width: 0 }}
          animate={{ width: `${pct}%` }}
          transition={{ duration: 0.4, ease: 'easeOut' }}
        />
      </div>
      <span className={`text-xs font-semibold w-20 text-right ${textColor}`}>{label}</span>
    </div>
  );
}
