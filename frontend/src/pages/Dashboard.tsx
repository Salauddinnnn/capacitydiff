import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  Activity,
  CheckCircle2,
  Clock,
  XCircle,
  Plus,
} from "lucide-react";

import { getAnalysisJobs } from "../api/analysis";
import type { AnalysisJob } from "../types/analysis";

export default function Dashboard() {
  const [jobs, setJobs] = useState<AnalysisJob[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadJobs() {
      try {
        const data = await getAnalysisJobs(100);

        if (active) {
          setJobs(data);
          setError("");
        }
      } catch {
        if (active) {
          setError("Unable to connect to CapacityDiff backend.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    void loadJobs();

    const interval = setInterval(loadJobs, 5000);

    return () => {
      active = false;
      clearInterval(interval);
    };
  }, []);

  const stats = [
    {
      title: "Recent Analyses",
      value: jobs.length,
      icon: Activity,
      color: "blue",
    },
    {
      title: "Completed",
      value: jobs.filter(
        (job) => job.status === "completed"
      ).length,
      icon: CheckCircle2,
      color: "green",
    },
    {
      title: "Running",
      value: jobs.filter(
        (job) => job.status === "running"
      ).length,
      icon: Clock,
      color: "yellow",
    },
    {
      title: "Execution Failed",
      value: jobs.filter(
        (job) => job.status === "failed"
      ).length,
      icon: XCircle,
      color: "red",
    },
  ];

  return (
    <section className="dashboard-page">
      <div className="page-heading">
        <div>
          <h1>Infrastructure Overview</h1>
          <p>
            Analyze performance, capacity and infrastructure
            impact before deployment.
          </p>
        </div>

        <Link to="/analysis/new" className="primary-button">
          <Plus size={18} />
          New Analysis
        </Link>
      </div>

      {error && (
        <div className="error-message">{error}</div>
      )}

      <div className="stats-grid">
        {stats.map((stat) => (
          <div className="stat-card" key={stat.title}>
            <div className={`stat-icon ${stat.color}`}>
              <stat.icon size={22} />
            </div>

            <p>{stat.title}</p>
            <h2>{loading || error ? "—" : stat.value}</h2>
          </div>
        ))}
      </div>

      <div className="content-card">
        <div className="card-heading">
          <h2>Recent Analysis Jobs</h2>
          <Link to="/history">View history</Link>
        </div>

        {loading ? (
          <p>Loading analysis jobs...</p>
        ) : error ? (
          <p>Analysis jobs unavailable.</p>
        ) : jobs.length === 0 ? (
          <p>No analysis jobs found.</p>
        ) : (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Analysis Name</th>
                  <th>Status</th>
                  <th>Expected RPS</th>
                  <th>Created</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                {jobs.slice(0, 5).map((job) => (
                  <tr key={job.id}>
                    <td>#{job.id}</td>
                    <td>{job.name}</td>

                    <td>
                      <span
                        className={`job-status ${job.status}`}
                      >
                        {job.status}
                      </span>
                    </td>

                    <td>{job.expected_rps}</td>

                    <td>
                      {new Date(
                        job.created_at
                      ).toLocaleDateString()}
                    </td>

                    <td>
                      <Link to={`/analysis/${job.id}`}>
                        View Details
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </section>
  );
}