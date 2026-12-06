export type AnalysisType = "demo" | "repository";


export interface OptimizationSettings {
  cpu_options: number[];
  memory_options_mb: number[];
  virtual_users: number;
  duration_seconds: number;
  warmup_seconds: number;
  repetitions: number;
  p95_threshold_ms: number;
  failure_rate_threshold: number;
  minimum_throughput_rps: number;
}

export interface ResourcePricing {
  cpu_hourly_rate: number;
  memory_gib_hourly_rate: number;
  fixed_hourly_cost: number;
  monthly_hours: number;
}

export interface OptimizationRequest {
  settings: OptimizationSettings;
  pricing: ResourcePricing;
}

export interface RepositoryConfig {
  optimization?: OptimizationRequest | null;
  repository_url: string;
  baseline_branch: string;
  candidate_branch: string;
  dockerfile: string;
  application_port: number;
  health_endpoint: string;
  benchmark_endpoint: string;
  http_method: "GET";
  expected_status_code: number;
  cpu_limit: number;
  memory_limit_mb: number;
  virtual_users: number;
  duration_seconds: number;
  warmup_seconds: number;
  repetitions: number;
  p95_threshold_ms: number;
  failure_rate_threshold: number;
  startup_timeout_seconds: number;
}

export type JobStatus =
  | "pending"
  | "running"
  | "completed"
  | "failed";

export type Verdict =
  | "PASS"
  | "FAIL"
  | "INCONCLUSIVE";

export interface AnalysisJobCreate {
  analysis_type?: AnalysisType;
  repository_config?: RepositoryConfig | null;

  name: string;
  expected_rps: number;
  hourly_replica_cost: number;
}

export interface AnalysisJob {
  analysis_type: AnalysisType;
  repository_config: RepositoryConfig | null;

  id: number;
  name: string;
  status: JobStatus;
  expected_rps: number;
  hourly_replica_cost: number;
  error_message: string | null;
  created_at: string;
  started_at: string | null;
  completed_at: string | null;
}

export interface StartAnalysisResponse {
  job_id: number;
  message: string;
}

export interface ImpactReport {
  id: number;
  job_id: number;
  report_id: string;
  verdict: Verdict;
  report_data: Record<string, unknown>;
  created_at: string;
}