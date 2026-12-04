import { GitBranch } from "lucide-react";

import type {
  AnalysisJob,
  ImpactReport,
} from "../types/analysis";

interface RepositoryMetadata {
  repository_url?: string;
  baseline?: {
    branch?: string;
    commit_sha?: string;
  };
  candidate?: {
    branch?: string;
    commit_sha?: string;
  };
}

interface CleanupMetadata {
  status?: string;
  errors?: string[];
}

interface Props {
  job: AnalysisJob;
  report: ImpactReport;
}

export default function RepositoryReport({
  job,
  report,
}: Props) {
  if (job.analysis_type !== "repository") {
    return null;
  }

  const config = job.repository_config;

  const repository = report.report_data
    .repository as RepositoryMetadata | undefined;

  const cleanup = report.report_data
    .cleanup as CleanupMetadata | undefined;

  return (
    <div className="content-card repository-report">
      <div className="card-heading">
        <h2>
          <GitBranch size={22} />
          Repository Analysis
        </h2>
      </div>

      <div className="repository-report-url">
        {repository?.repository_url ??
          config?.repository_url ??
          "Repository unavailable"}
      </div>

      <div className="repository-field-grid">
        <div className="repository-branch-card">
          <small>Baseline Branch</small>
          <strong>
            {repository?.baseline?.branch ??
              config?.baseline_branch ??
              "Unavailable"}
          </strong>
          <small>Commit SHA</small>
          <code>
            {repository?.baseline?.commit_sha ??
              "Unavailable"}
          </code>
        </div>

        <div className="repository-branch-card">
          <small>Candidate Branch</small>
          <strong>
            {repository?.candidate?.branch ??
              config?.candidate_branch ??
              "Unavailable"}
          </strong>
          <small>Commit SHA</small>
          <code>
            {repository?.candidate?.commit_sha ??
              "Unavailable"}
          </code>
        </div>
      </div>

      {config && (
        <div className="repository-report-metadata">
          <div>
            <span>CPU Limit</span>
            <strong>{config.cpu_limit} vCPU</strong>
          </div>

          <div>
            <span>Memory Limit</span>
            <strong>{config.memory_limit_mb} MB</strong>
          </div>

          <div>
            <span>Benchmark Endpoint</span>
            <strong>{config.benchmark_endpoint}</strong>
          </div>

          <div>
            <span>Virtual Users</span>
            <strong>{config.virtual_users}</strong>
          </div>

          <div>
            <span>Benchmark Duration</span>
            <strong>{config.duration_seconds}s</strong>
          </div>

          <div>
            <span>Repetitions</span>
            <strong>{config.repetitions}</strong>
          </div>
        </div>
      )}

      <div className="repository-cleanup">
        <span>Resource Cleanup</span>

        <strong
          style={{
            color:
              cleanup?.status === "completed"
                ? "#4ade80"
                : "#fbbf24",
          }}
        >
          {cleanup?.status ?? "Unavailable"}
        </strong>
      </div>

      {cleanup?.errors?.map((error, index) => (
        <div className="error-message" key={index}>
          {error}
        </div>
      ))}
    </div>
  );
}
