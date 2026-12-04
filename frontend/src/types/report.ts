import type { Verdict } from "./analysis";

export interface MetricComparison {
  baseline?: number | null;
  candidate?: number | null;
  change_percent?: number | null;
  threshold_percent?: number | null;
  verdict?: Verdict;
}

export interface CapacityComparison {
  verdict: Verdict;
  reason?: string;

  baseline_status?: string;
  candidate_status?: string;

  baseline_observed_rps?: number | null;
  candidate_observed_rps?: number | null;

  baseline_max_users?: number | null;
  candidate_max_users?: number | null;

  capacity_comparison_exact?: boolean;
  estimation_type?: string;
}

export interface InfrastructureImpact {
  estimation_type?: string;
  reason?: string;

  additional_replicas?: number | null;
  monthly_cost_difference_usd?: number | null;
  annual_cost_difference_usd?: number | null;
  cost_change_percent?: number | null;
}

export interface Recommendation {
  category: string;
  priority: string;
  issue: string;
  recommendation: string;
}

export interface PerformanceChartData {
  metric: string;
  baseline: number;
  candidate: number;
  unit: string;
  changePercent: number | null;
  verdict: Verdict;
}