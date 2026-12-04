import { useState } from "react";
import type { FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { Play, FlaskConical } from "lucide-react";
import axios from "axios";

import {
  createAnalysisJob,
  startAnalysis,
} from "../api/analysis";

export default function NewAnalysis() {
  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [expectedRps, setExpectedRps] = useState("1000");
  const [hourlyCost, setHourlyCost] = useState("0.05");

  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [createdJobId, setCreatedJobId] = useState<number | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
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

    setSubmitting(true);

    try {
      let jobId = createdJobId;

      if (jobId === null) {
        const job = await createAnalysisJob({
          name: name.trim(),
          expected_rps: rps,
          hourly_replica_cost: cost,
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
                onChange={(e) =>
                  setExpectedRps(e.target.value)
                }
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
                onChange={(e) =>
                  setHourlyCost(e.target.value)
                }
                required
              />

              <small>
                Estimated hourly infrastructure cost
                for one application replica.
              </small>
            </div>
          </fieldset>

          <div className="info-message">
            CapacityDiff will benchmark the configured
            baseline and candidate applications, compare
            resource usage and generate an impact report.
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