import TrafficSimulation from "../components/TrafficSimulation";
import InvestigationReport from "../components/InvestigationReport";
import OptimizationReport from "../components/OptimizationReport";
import RepositoryReport from "../components/RepositoryReport";
import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";

import PerformanceReport from "../components/PerformanceReport";
import InfrastructureReport from "../components/InfrastructureReport";
import RecommendationsReport from "../components/RecommendationsReport";

import {
  Activity,
  Clock,
  ArrowLeft,
  CheckCircle2,
  AlertCircle,
  Play,
} from "lucide-react";

import {
  getAnalysisJob,
  getImpactReport,
  startAnalysis,
} from "../api/analysis";

import type {
  AnalysisJob,
  ImpactReport,
} from "../types/analysis";

export default function AnalysisDetails() {
  const { jobId } = useParams();

  return (
    <AnalysisDetailsContent
      key={jobId}
      id={Number(jobId)}
    />
  );
}

function AnalysisDetailsContent({ id }: { id: number }) {
  const [job, setJob] = useState<AnalysisJob | null>(null);
  const [report, setReport] = useState<ImpactReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");

  useEffect(() => {
    let active = true;
    let timer: ReturnType<typeof setTimeout>;

    

    async function loadAnalysis() {
      if (!Number.isInteger(id) || id <= 0) {
        setError("Invalid analysis ID.");
        setLoading(false);
        return;
      }

      let shouldPoll = true;

      try {
        const data = await getAnalysisJob(id);

        if (!active) return;

        setJob(data);
        setError("");

        if (data.status === "completed") {
          const impactReport = await getImpactReport(id);

          if (!active) return;

          setReport(impactReport);
          shouldPoll = false;
        }

        if (data.status === "failed") {
          shouldPoll = false;
        }
      } catch {
        if (active) {
          setError("Unable to fetch analysis details.");
        }
      } finally {
        if (active) {
          setLoading(false);

          if (shouldPoll) {
            timer = setTimeout(loadAnalysis, 5000);
          }
        }
      }
    }

    void loadAnalysis();

    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [id]);

  async function handleStart() {
    setStarting(true);
    setActionError("");

    try {
      await startAnalysis(id);

      const updatedJob = await getAnalysisJob(id);

      setJob(updatedJob);
    } catch {
      setActionError(
        "Unable to start analysis. Another job may be running."
      );
    } finally {
      setStarting(false);
    }
  }

  if (loading) {
    return <p>Loading analysis details...</p>;
  }

  if (!job) {
    return (
      <div className="error-message">
        {error || "Analysis not found."}
      </div>
    );
  }

  return (
    <section className="dashboard-page">
      <Link to="/history" className="back-link">
        <ArrowLeft size={18} />
        Back to Analysis History
      </Link>

      <div className="page-heading">
        <div>
          <h1>{job.name}</h1>
          <p>Analysis #{job.id}</p>
        </div>

        <span className={`job-status ${job.status}`}>
          {job.status}
        </span>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {actionError && (
        <div className="error-message">
          {actionError}
        </div>
      )}

      <div className="stats-grid">
        <div className="stat-card">
          <Activity size={22} />

          <p>Expected Traffic</p>

          <h2>{job.expected_rps} RPS</h2>
        </div>

        <div className="stat-card">
          <p>Hourly Replica Cost</p>

          <h2>${job.hourly_replica_cost}</h2>
        </div>

        <div className="stat-card">
          <Clock size={22} />

          <p>Execution Status</p>

          <h2>{job.status}</h2>
        </div>

        <div className="stat-card">
          <p>Analysis Verdict</p>

          <h2>
            {report?.verdict ??
              (job.status === "failed" ? "Unavailable" : "Pending")}
          </h2>
        </div>
      </div>

      {job.status === "pending" && (
        <div className="content-card">
          <h2>Ready for Analysis</h2>

          <p>This analysis has not started yet.</p>

          <button
            className="primary-button"
            onClick={handleStart}
            disabled={starting}
          >
            <Play size={18} />

            {starting ? "Starting..." : "Start Analysis"}
          </button>
        </div>
      )}

      {job.status === "running" && (
        <div className="content-card">
          <Activity size={28} />

          <h2>Analysis in Progress</h2>

          <p>
            CapacityDiff is executing benchmarks,
            profiling resources and estimating capacity.
          </p>

          <div className="indeterminate-progress">
            <div />
          </div>

          <small>
            Job status refreshes automatically every 5 seconds.
          </small>
        </div>
      )}

      {job.status === "failed" && (
        <div className="content-card">
          <AlertCircle size={28} />

          <h2>Execution Failed</h2>

          <p>
            {job.error_message || "Unknown execution error."}
          </p>
        </div>
      )}

      {job.status === "completed" && !report && (
        <div className="content-card">
          <Clock size={28} />

          <h2>Loading Impact Report</h2>

          <p>Retrieving the completed analysis report.</p>
        </div>
      )}

      {job.status === "completed" && report && (
        <>
          <div className="content-card">
            <CheckCircle2 size={28} />

            <h2>Analysis Completed</h2>

            <p>Report ID: {report.report_id}</p>

            <span
              className={`verdict ${report.verdict.toLowerCase()}`}
            >
              {report.verdict}
            </span>

            <p>
              Generated:{" "}
              {new Date(report.created_at).toLocaleString()}
            </p>
          </div>

          <RepositoryReport job={job} report={report} />
              <PerformanceReport report={report} />
          <InfrastructureReport report={report} />
              <TrafficSimulation report={report} />
<OptimizationReport report={report} />
          <InvestigationReport report={report} />
              <RecommendationsReport report={report} />
        </>
      )}
    </section>
  );
}