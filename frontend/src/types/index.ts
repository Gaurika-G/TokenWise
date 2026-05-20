export type PlanTier = 'free' | 'pro' | 'enterprise';

export interface TokenEstimate {
  input_tokens_low: number;
  input_tokens_high: number;
  output_tokens_low: number;
  output_tokens_high: number;
  total_low: number;
  total_high: number;
  total_mid: number;
}

export interface CostEstimate {
  cost_low: number;
  cost_mid: number;
  cost_high: number;
  display_low: string;
  display_mid: string;
  display_high: string;
}

export interface ModelRecommendation {
  model_id: string;
  display_name: string;
  provider: string;
  family: 'claude' | 'gpt' | 'gemini';
  reason: string;
  quality_tier: 1 | 2 | 3;
  speed: 'very_fast' | 'fast' | 'medium' | 'slow';
  cost_estimate: CostEstimate;
  strengths: string[];
  context_window: number;
}

export interface AnalyzeResponse {
  primary: ModelRecommendation;
  cheaper_alternative: ModelRecommendation | null;
  best_quality_alternative: ModelRecommendation | null;
  token_estimate: TokenEstimate;
  task_type: string;
  secondary_tasks: string[];
  classification_confidence: number;
  complexity_score: number;
  classification_reasoning: string;
  plan_tier: string;
  tokens_used_this_month: number;
  tokens_remaining: number;
  budget_remaining: number;
  budget_total: number;
  within_budget: boolean;
}
