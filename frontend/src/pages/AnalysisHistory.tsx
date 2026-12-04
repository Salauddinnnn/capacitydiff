import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Search, RefreshCw, Plus } from "lucide-react";

import { getAnalysisJobs } from "../api/analysis";
import type { AnalysisJob } from "../types/analysis";

export default function AnalysisHistory() {
  const [jobs, setJobs] = useState<AnalysisJob[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("all");
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    let active = true;

    async function loadHistory() {
      setLoading(true);
      setError("");

      try {
        const data = await getAnalysisJobs(100);

        if (active) {
          setJobs(data);
        }
      } catch {
        if (active) {
          setError("Unable to load analysis history.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    void loadHistory();

    return () => {
      active = false;
    };
  }, [refreshKey]);

  const filteredJobs = jobs.filter((job) => {
    const query = search.trim().toLowerCase();

    const matchesSearch =
      job.name.toLowerCase().includes(query) ||
      String(job.id).includes(query);

    const matchesStatus =
      status === "all" || job.status === status;

    return matchesSearch && matchesStatus;
  });

  return (
    <section className="dashboard-page">
      <div className="page-heading">
        <div>
          <h1>Analysis History</h1>
          <p>
            Review and track previous infrastructure analyses.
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

      <div className="content-card">
        <div className="history-toolbar">
          <div className="search-box">
            <Search size={18} />

            <input
              type="search"
              aria-label="Search analyses"
              placeholder="Search analyses..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <select
            aria-label="Filter by status"
            value={status}
            onChange={(e) => setStatus(e.target.value)}
          >
            <option value="all">All Statuses</option>
            <option value="pending">Pending</option>
            <option value="running">Running</option>
            <option value="completed">Completed</option>
            <option value="failed">Failed</option>
          </select>

          <button
            className="secondary-button"
            disabled={loading}
            onClick={() => setRefreshKey((key) => key + 1)}
          >
            <RefreshCw size={16} />
            Refresh
          </button>
        </div>

        {loading ? (
          <p>Loading analysis history...</p>
        ) : error ? (
          <p>Analysis history unavailable.</p>
        ) : filteredJobs.length === 0 ? (
          <p>No matching analyses found.</p>
        ) : (
          <div className="table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Analysis Name</th>
                  <th>Status</th>
                  <th>Expected RPS</th>
                  <th>Hourly Cost</th>
                  <th>Created</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                {filteredJobs.map((job) => (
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
                    <td>${job.hourly_replica_cost}</td>

                    <td>
                      {new Date(
                        job.created_at
                      ).toLocaleString()}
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

        {!loading && !error && (
          <div className="table-footer">
            Showing {filteredJobs.length} of {jobs.length} loaded analyses
          </div>
        )}
      </div>
    </section>
  );
}