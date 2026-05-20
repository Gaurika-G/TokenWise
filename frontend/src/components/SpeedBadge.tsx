import React from 'react';
import { Zap } from 'lucide-react';

const SPEED_CONFIG: Record<string, { label: string; color: string; bars: number }> = {
  very_fast: { label: 'Very Fast', color: 'text-emerald-600', bars: 4 },
  fast: { label: 'Fast', color: 'text-green-600', bars: 3 },
  medium: { label: 'Medium', color: 'text-yellow-600', bars: 2 },
  slow: { label: 'Slow', color: 'text-red-500', bars: 1 },
};

export function SpeedBadge({ speed }: { speed: string }) {
  const cfg = SPEED_CONFIG[speed] ?? SPEED_CONFIG.medium;
  return (
    <span className={`inline-flex items-center gap-1 text-xs font-medium ${cfg.color}`}>
      <Zap size={11} className="fill-current" />
      {cfg.label}
    </span>
  );
}
