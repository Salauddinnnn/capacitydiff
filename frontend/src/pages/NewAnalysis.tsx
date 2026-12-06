import OptimizationSettings from "../components/OptimizationSettings";
import { useState } from "react";
import type { FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { Play, FlaskConical, GitBranch } from "lucide-react";
import axios from "axios";

import {
  createAnalysisJob,
  startAnalysis,
} from "../api/analysis";

import type {
  AnalysisType,
  RepositoryConfig,
} from "../types/analysis";

const defaultRepositoryConfig: RepositoryConfig = {
  repository_url: "",
  baseline_branch: "main",
  candidate_branch: "candidate",
  dockerfile: "Dockerfile",
  application_port: 8000,
  health_endpoint: "/health",
  benchmark_endpoint: "/",
  http_method: "GET",
  expected_status_code: 200,
  cpu_limit: 1,
  memory_limit_mb: 256,
  virtual_users: 20,
  duration_seconds: 30,
  warmup_seconds: 10,
  repetitions: 3,
  p95_threshold_ms: 200,
  failure_rate_threshold: 1,
  startup_timeout_seconds: 60,
};

export default function NewAnalysis() {
  const navigate = useNavigate();

  const [analysisType, setAnalysisType] =
    useState<AnalysisType>("demo");

  const [repositoryConfig, setRepositoryConfig] =
    useState<RepositoryConfig>(defaultRepositoryConfig);

  const [name, setName] = useState("");
  const [expectedRps, setExpectedRps] = useState("1000");
  const [hourlyCost, setHourlyCost] = useState("0.05");

  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [createdJobId, setCreatedJobId] =
    useState<number | null>(null);

  function updateConfig<K extends keyof RepositoryConfig>(
    key: K,
    value: RepositoryConfig[K]
  ) {
    setRepositoryConfig((previous) => ({
      ...previous,
      [key]: value,
    }));
  }

  async function handleSubmit(
    event: FormEvent<HTMLFormElement>
  ) {
    event.preventDefault();

    if (submitting) return;

    setError("");

    const rps = Number(expectedRps);
    const cost = Number(hourlyCost);

    if (
      !name.trim() ||
      !expectedRps.trim() ||
      !hourlyCost.trim() ||
      !Number.isFinite(rps) ||
      !Number.isFinite(cost) ||
      rps <= 0 ||
      cost < 0
    ) {
      setError("Please enter valid analysis parameters.");
      return;
    }

    if (analysisType === "repository") {
      const githubPattern =
        /^https:\/\/github\.com\/[A-Za-z0-9-]+\/[A-Za-z0-9_.-]+\/?$/;

      if (
        !githubPattern.test(
          repositoryConfig.repository_url.trim()
        )
      ) {
        setError("Please enter a valid HTTPS GitHub repository URL.");
        return;
      }

      if (
        !repositoryConfig.baseline_branch.trim() ||
        !repositoryConfig.candidate_branch.trim() ||
        !repositoryConfig.dockerfile.trim()
      ) {
        setError("Repository configuration is incomplete.");
        return;
      }

      if (
        repositoryConfig.baseline_branch.trim() ===
        repositoryConfig.candidate_branch.trim()
      ) {
        setError("Select two different branches for comparison.");
        return;
      }
    }

    setSubmitting(true);

    try {
      let jobId = createdJobId;

      if (jobId === null) {
        const job = await createAnalysisJob({
          name: name.trim(),
          analysis_type: analysisType,
          expected_rps: rps,
          hourly_replica_cost: cost,
          repository_config:
            analysisType === "repository"
              ? {
                  ...repositoryConfig,
                  repository_url:
                    repositoryConfig.repository_url.trim(),
                  baseline_branch:
                    repositoryConfig.baseline_branch.trim(),
                  candidate_branch:
                    repositoryConfig.candidate_branch.trim(),
                  dockerfile:
                    repositoryConfig.dockerfile.trim(),
                }
              : null,
        });

        jobId = job.id;
        setCreatedJobId(job.id);
      }

      await startAnalysis(jobId);

      navigate(`/analysis/${jobId}`);
    } catch (err) {
      const detail = axios.isAxiosError(err)
        ? err.response?.data?.detail
        : null;

      setError(
        typeof detail === "string"
          ? detail
          : Array.isArray(detail)
            ? detail
                .map((item) =>
                  `${item.loc?.join(".") ?? "Field"}: ${item.msg}`
                )
                .join(" | ")
            : "Unable to start analysis. Please check the backend."
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section className="dashboard-page">
      <div className="page-heading">
        <div>
          <h1>New Analysis</h1>
          <p>
            Evaluate performance, capacity and projected
            infrastructure costs.
          </p>
        </div>
      </div>

      <div className="content-card analysis-form-card">
        <div className="card-heading">
          <h2>
            <FlaskConical size={22} />
            Analysis Configuration
          </h2>
        </div>

        {error && (
          <div className="error-message">{error}</div>
        )}

        <form
          className="analysis-form"
          onSubmit={handleSubmit}
        >
          <fieldset disabled={submitting || createdJobId !== null}>
        {analysisType === "repository" && (
          <OptimizationSettings
            value={repositoryConfig.optimization ?? null}
            onChange={(value) =>
              updateConfig("optimization", value)
            }
          />
        )}


            <div className="form-group">
              <label>Analysis Mode</label>

              <div className="analysis-mode-grid">
                <button
                  type="button"
                  aria-pressed={analysisType === "demo"}
                  className={`analysis-mode-card ${
                    analysisType === "demo" ? "selected" : ""
                  }`}
                  onClick={() => setAnalysisType("demo")}
                >
                  <FlaskConical size={24} />
                  <strong>Demo Analysis</strong>
                  <small>Built-in benchmark applications</small>
                </button>

                <button
                  type="button"
                  aria-pressed={analysisType === "repository"}
                  className={`analysis-mode-card ${
                    analysisType === "repository" ? "selected" : ""
                  }`}
                  onClick={() => setAnalysisType("repository")}
                >
                  <GitBranch size={24} />
                  <strong>Repository Analysis</strong>
                  <small>Compare GitHub branches</small>
                </button>
              </div>
            </div>

            <div className="form-group">
              <label htmlFor="name">Analysis Name</label>
              <input
                id="name"
                type="text"
                placeholder="Example: Checkout API Optimization"
                value={name}
                maxLength={255}
                onChange={(e) => setName(e.target.value)}
                required
              />
            </div>

            {analysisType === "repository" && (
              <div className="repository-config-section">

                <h3>Repository Configuration</h3>

                <div className="form-group">
                  <label htmlFor="repository-url">
                    GitHub Repository URL
                  </label>
                  <input
                    id="repository-url"
                    type="url"
                    placeholder="https://github.com/owner/repository"
                    value={repositoryConfig.repository_url}
                    onChange={(e) =>
                      updateConfig("repository_url", e.target.value)
                    }
                    required
                  />
                  <small>
                    Use only public repositories that you own or trust.
                  </small>
                </div>

                <div className="repository-field-grid">

                  <div className="form-group">
                    <label htmlFor="baseline">Baseline Branch</label>
                    <input
                      id="baseline"
                      value={repositoryConfig.baseline_branch}
                      onChange={(e) =>
                        updateConfig("baseline_branch", e.target.value)
                      }
                      maxLength={255}
                      required
                    />
                  </div>

                  <div className="form-group">
                    <label htmlFor="candidate">Candidate Branch</label>
                    <input
                      id="candidate"
                      value={repositoryConfig.candidate_branch}
                      onChange={(e) =>
                        updateConfig("candidate_branch", e.target.value)
                      }
                      maxLength={255}
                      required
                    />
                  </div>

                  <div className="form-group">
                    <label htmlFor="dockerfile">Dockerfile Path</label>
                    <input
                      id="dockerfile"
                      value={repositoryConfig.dockerfile}
                      onChange={(e) =>
                        updateConfig("dockerfile", e.target.value)
                      }
                      required
                    />
                  </div>

                  <div className="form-group">
                    <label htmlFor="port">Application Port</label>
                    <input
                      id="port"
                      type="number"
                      min="1"
                      max="65535"
                      value={repositoryConfig.application_port}
                      onChange={(e) =>
                        updateConfig(
                          "application_port",
                          Number(e.target.value)
                        )
                      }
                      required
                    />
                  </div>

                  <div className="form-group">
                    <label htmlFor="health">Health Endpoint</label>
                    <input
                      id="health"
                      value={repositoryConfig.health_endpoint}
                      onChange={(e) =>
                        updateConfig("health_endpoint", e.target.value)
                      }
                      required
                    />
                  </div>

                  <div className="form-group">
                    <label htmlFor="benchmark">Benchmark Endpoint</label>
                    <input
                      id="benchmark"
                      value={repositoryConfig.benchmark_endpoint}
                      onChange={(e) =>
                        updateConfig("benchmark_endpoint", e.target.value)
                      }
                      required
                    />
                  </div>

                </div>
              </div>
            )}


            {analysisType === "repository" && (
              <details className="advanced-benchmark-settings">
                <summary>Advanced Benchmark Settings</summary>

                <div className="repository-field-grid">
                  {([
                    ["cpu_limit", "CPU Limit (vCPU)", 0.25, 2, 0.25],
                    ["memory_limit_mb", "Memory Limit (MB)", 128, 1024, 1],
                    ["virtual_users", "Virtual Users", 1, 400, 1],
                    ["duration_seconds", "Duration (seconds)", 10, 300, 1],
                    ["warmup_seconds", "Warmup (seconds)", 5, 60, 1],
                    ["repetitions", "Repetitions", 3, 5, 1],
                    ["p95_threshold_ms", "P95 Threshold (ms)", 0.01, 10000, 0.01],
                    ["failure_rate_threshold", "Failure Rate Threshold (%)", 0.01, 100, 0.01],
                    ["startup_timeout_seconds", "Startup Timeout (seconds)", 10, 300, 1],
                    ["expected_status_code", "Expected HTTP Status", 200, 299, 1],
                  ] as const).map(([key, label, min, max, step]) => (
                    <div className="form-group" key={key}>
                      <label htmlFor={key}>{label}</label>
                      <input
                        id={key}
                        type="number"
                        min={min}
                        max={max}
                        step={step}
                        value={repositoryConfig[key]}
                        onChange={(e) =>
                          updateConfig(key, Number(e.target.value))
                        }
                        required
                      />
                    </div>
                  ))}
                </div>

                <small>
                  Higher load and longer durations increase
                  analysis time and local resource consumption.
                </small>
              </details>
            )}

            <div className="form-group">
              <label htmlFor="rps">
                Expected Production Traffic (RPS)
              </label>
              <input
                id="rps"
                type="number"
                min="0.01"
                step="any"
                value={expectedRps}
                onChange={(e) => setExpectedRps(e.target.value)}
                required
              />
              <small>
                Expected requests per second in production.
              </small>
            </div>

            <div className="form-group">
              <label htmlFor="cost">
                Hourly Cost per Replica (USD)
              </label>
              <input
                id="cost"
                type="number"
                min="0"
                step="any"
                value={hourlyCost}
                onChange={(e) => setHourlyCost(e.target.value)}
                required
              />
              <small>
                Estimated hourly infrastructure cost for one replica.
              </small>
            </div>
          </fieldset>

          <div className="info-message">
            {analysisType === "repository"
              ? "CapacityDiff will clone both branches, build Docker images, benchmark each application and generate an infrastructure impact report."
              : "CapacityDiff will benchmark the configured baseline and candidate applications and generate an impact report."}
          </div>

          <button
            type="submit"
            className="primary-button"
            disabled={submitting}
          >
            <Play size={18} />

            {submitting
              ? "Starting Analysis..."
              : createdJobId !== null
                ? "Retry Start"
                : "Start Analysis"}
          </button>

          {createdJobId !== null && !submitting && (
            <button
              type="button"
              onClick={() =>
                navigate(`/analysis/${createdJobId}`)
              }
            >
              View Created Job
            </button>
          )}
        </form>
      </div>
    </section>
  );
}
