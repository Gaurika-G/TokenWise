import React from 'react';
import { motion } from 'framer-motion';
import { Star, TrendingDown, Award, ChevronRight } from 'lucide-react';
import { ProviderBadge } from './ProviderBadge';
import { SpeedBadge } from './SpeedBadge';
import type { ModelRecommendation } from '../types';

type Variant = 'primary' | 'cheaper' | 'quality';

const VARIANT_CONFIG = {
  primary: {
    icon: Star,
    label: 'Recommended',
    gradient: 'from-violet-600 to-purple-700',
    border: 'border-violet-300',
    bg: 'bg-white',
    labelBg: 'bg-violet-600',
    glow: 'shadow-violet-100',
  },
  cheaper: {
    icon: TrendingDown,
    label: 'Most Affordable',
    gradient: 'from-emerald-500 to-teal-600',
    border: 'border-emerald-200',
    bg: 'bg-white',
    labelBg: 'bg-emerald-500',
    glow: 'shadow-emerald-50',
  },
  quality: {
    icon: Award,
    label: 'Best Quality',
    gradient: 'from-amber-500 to-orange-600',
    border: 'border-amber-200',
    bg: 'bg-white',
    labelBg: 'bg-amber-500',
    glow: 'shadow-amber-50',
  },
};

const QUALITY_STARS = ['', '⭐', '⭐⭐', '⭐⭐⭐'];

interface Props {
  model: ModelRecommendation;
  variant: Variant;
  index?: number;
}

export function ModelCard({ model, variant, index = 0 }: Props) {
  const cfg = VARIANT_CONFIG[variant];
  const Icon = cfg.icon;
  const isPrimary = variant === 'primary';

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25, delay: index * 0.06 }}
      className={`relative rounded-2xl border-2 ${cfg.border} ${cfg.bg} shadow-lg ${cfg.glow} overflow-hidden ${isPrimary ? 'shadow-xl' : ''}`}
    >
      {/* Header bar */}
      <div className={`bg-gradient-to-r ${cfg.gradient} px-4 py-2.5 flex items-center justify-between`}>
        <span className="flex items-center gap-1.5 text-white text-xs font-semibold">
          <Icon size={13} />
          {cfg.label}
        </span>
        <ProviderBadge provider={model.provider} />
      </div>

      <div className="p-4">
        {/* Model name */}
        <div className="flex items-start justify-between mb-2">
          <div>
            <h3 className={`font-bold text-gray-900 ${isPrimary ? 'text-xl' : 'text-base'}`}>
              {model.display_name}
            </h3>
            <div className="flex items-center gap-2 mt-0.5">
              <span className="text-gray-500 text-xs">{QUALITY_STARS[model.quality_tier]} Quality Tier {model.quality_tier}</span>
              <span className="text-gray-300">·</span>
              <SpeedBadge speed={model.speed} />
            </div>
          </div>
          {isPrimary && (
            <div className="text-right">
              <div className="text-2xl font-bold text-violet-700">{model.cost_estimate.display_mid}</div>
              <div className="text-xs text-gray-400">estimated cost</div>
            </div>
          )}
        </div>

        {/* Reason */}
        <p className="text-sm text-gray-600 mb-3 leading-relaxed">{model.reason}</p>

        {/* Cost range */}
        {!isPrimary && (
          <div className="flex items-center gap-1.5 mb-3">
            <span className="text-base font-bold text-gray-800">{model.cost_estimate.display_mid}</span>
            <span className="text-xs text-gray-400">({model.cost_estimate.display_low} – {model.cost_estimate.display_high})</span>
          </div>
        )}

        {/* Strengths */}
        <div className="flex flex-wrap gap-1.5">
          {model.strengths.slice(0, 4).map(s => (
            <span key={s} className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded-full text-xs capitalize">
              {s.replace(/_/g, ' ')}
            </span>
          ))}
        </div>

        {isPrimary && (
          <div className="mt-3 pt-3 border-t border-gray-100 flex items-center justify-between text-xs text-gray-500">
            <span>Context: {(model.context_window / 1000).toFixed(0)}K tokens</span>
            <span className="flex items-center gap-0.5 text-violet-600 font-medium">
              Use this model <ChevronRight size={11} />
            </span>
          </div>
        )}
      </div>
    </motion.div>
  );
}
