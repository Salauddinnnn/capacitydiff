import { Cpu } from "lucide-react";
import type { ImpactReport } from "../types/analysis";

interface ResourceProfile {
  cpu_limit: number;
  memory_limit_mb: number;
  projected_replicas?: number;
  projected_monthly_cost_usd?: number;
  projected_annual_cost_usd?: number;
  evaluation: {
    eligible: boolean;
    median_p95_latency_ms: number;
    rejection_reasons: string[];
  };
  capacity_validation?: {
    status: string;
    observed_capacity_rps: number;
  };
}

interface OptimizationResult {
  status: string;
  total_profiles: number;
  eligible_profiles: number;
  recommended_profile: ResourceProfile | null;
  ranked_profiles: ResourceProfile[];
  rejected_profiles: ResourceProfile[];
}

const money = (value?: number) =>
  value === undefined
    ? "—"
    : value.toLocaleString("en-US", {
        style: "currency",
        currency: "USD",
      });

export default function OptimizationReport({
  report,
}: {
  report: ImpactReport;
}) {
  const result = report.report_data
    .resource_optimization as OptimizationResult | undefined;

  if (!result) return null;

  const best = result.recommended_profile;

  return (
    <section className="optimization-panel">
      <h2>
        <Cpu size={22} /> Infrastructure Right-Sizing
      </h2>

      <p className="optimization-note">
        Tested {result.total_profiles} configurations.
        {" "}{result.eligible_profiles} eligible for ranking.
      </p>

      {best ? (
        <div className="optimization-summary">
          <div>
            <span>Recommended CPU</span>
            <strong>{best.cpu_limit} vCPU</strong>
          </div>
          <div>
            <span>Recommended Memory</span>
            <strong>{best.memory_limit_mb} MiB</strong>
          </div>
          <div>
            <span>Projected Replicas</span>
            <strong>{best.projected_replicas}</strong>
          </div>
          <div>
            <span>Projected Monthly Cost</span>
            <strong>
              {money(best.projected_monthly_cost_usd)}
            </strong>
          </div>
        </div>
      ) : (
        <p className="optimization-note">
          No eligible recommendation. Performance
          requirements or capacity estimation criteria
          were not satisfied.
        </p>
      )}

      <h3>Resource configuration comparison</h3>

      <div className="optimization-table-wrapper">
        <table className="optimization-table">
          <thead>
            <tr>
              <th>CPU</th>
              <th>RAM</th>
              <th>P95</th>
              <th>Capacity</th>
              <th>Replicas</th>
              <th>Monthly cost</th>
              <th>Result</th>
            </tr>
          </thead>
          <tbody>
            {[
              ...result.ranked_profiles,
              ...result.rejected_profiles,
            ].map((profile) => (
              <tr
                key={`${profile.cpu_limit}-${profile.memory_limit_mb}`}
              >
                <td>{profile.cpu_limit} vCPU</td>
                <td>{profile.memory_limit_mb} MiB</td>
                <td>
                  {profile.evaluation.median_p95_latency_ms.toFixed(1)} ms
                </td>
                <td>
                  {profile.capacity_validation?.status ===
                  "capacity_boundary_estimated"
                    ? `${profile.capacity_validation.observed_capacity_rps.toFixed(1)} RPS`
                    : "Not established"}
                </td>
                <td>{profile.projected_replicas ?? "—"}</td>
                <td>
                  {profile.evaluation.eligible
                    ? money(profile.projected_monthly_cost_usd)
                    : "—"}
                </td>
                <td>
                  {profile.evaluation.eligible
                    ? "Eligible"
                    : "Not eligible"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {result.rejected_profiles.length > 0 && (
        <>
          <h3>Excluded configurations</h3>
          {result.rejected_profiles.map((profile) => (
            <div
              className="optimization-note"
              key={`${profile.cpu_limit}-${profile.memory_limit_mb}`}
            >
              <strong>
                {profile.cpu_limit} vCPU /{" "}
                {profile.memory_limit_mb} MiB
              </strong>
              <p>
                {profile.evaluation.rejection_reasons.join("; ")}
              </p>
            </div>
          ))}
        </>
      )}

      <p className="optimization-note">
        Costs are projections based on supplied pricing,
        estimated capacity and linear replica scaling.
        Production capacity and actual savings are not
        guaranteed.
      </p>
    </section>
  );
}
