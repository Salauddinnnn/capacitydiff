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
  name: string;
  expected_rps: number;
  hourly_replica_cost: number;
}

export interface AnalysisJob {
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