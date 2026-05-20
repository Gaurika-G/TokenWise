import React from 'react';

const PROVIDER_COLORS: Record<string, { bg: string; text: string; border: string }> = {
  Anthropic: { bg: 'bg-orange-50', text: 'text-orange-700', border: 'border-orange-200' },
  OpenAI: { bg: 'bg-green-50', text: 'text-green-700', border: 'border-green-200' },
  Google: { bg: 'bg-blue-50', text: 'text-blue-700', border: 'border-blue-200' },
};

const PROVIDER_ICONS: Record<string, string> = {
  Anthropic: '⬡',
  OpenAI: '◎',
  Google: '◈',
};

export function ProviderBadge({ provider }: { provider: string }) {
  const colors = PROVIDER_COLORS[provider] ?? { bg: 'bg-gray-50', text: 'text-gray-700', border: 'border-gray-200' };
  return (
    <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium border ${colors.bg} ${colors.text} ${colors.border}`}>
      <span>{PROVIDER_ICONS[provider] ?? '●'}</span>
      {provider}
    </span>
  );
}
