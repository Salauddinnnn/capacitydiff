import {
  Server,
  DollarSign,
  Layers,
  AlertTriangle,
  Gauge,
} from "lucide-react";

import type { ImpactReport } from "../types/analysis";

import type {
  CapacityComparison,
  InfrastructureImpact,
} from "../types/report";

interface Props {
  report: ImpactReport;
}

interface RegressionAnalysis {
  capacity_analysis?: CapacityComparison;
}

function formatNumber(
  value: number | null | undefined,
  decimals = 2
) {
  return typeof value === "number" && Number.isFinite(value)
    ? value.toFixed(decimals)
    : "Unavailable";
}

function formatCurrency(value: number | null | undefined) {
  if (typeof value !== "number" || !Number.isFinite(value)) {
    return "Unavailable";
  }

  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(value);
}

export default function InfrastructureReport({ report }: Props) {
  const regression = report.report_data
    .regression_analysis as RegressionAnalysis | undefined;

  const capacity = regression?.capacity_analysis;

  const impact = report.report_data
    .infrastructure_impact as InfrastructureImpact | undefined;

  const costAvailable =
    impact?.estimation_type === "projected" &&
    typeof impact.monthly_cost_difference_usd === "number" &&
    Number.isFinite(impact.monthly_cost_difference_usd);

  return (
    <section className="infrastructure-report">
      <div className="report-section-heading">
        <div>
          <h2>Capacity Analysis</h2>
          <p>
            Estimated service capacity under benchmark conditions
          </p>
        </div>

        <span
          className={`verdict ${
            capacity?.verdict?.toLowerCase() ?? "inconclusive"
          }`}
        >
          {capacity?.verdict ?? "INCONCLUSIVE"}
        </span>
      </div>

      <div className="performance-grid">
        <div className="content-card infrastructure-card">
          <div className="metric-title">
            <Gauge size={20} />
            <h3>Baseline Capacity</h3>
          </div>

          <div className="infrastructure-value">
            {formatNumber(capacity?.baseline_observed_rps)}
          </div>

          <p>Observed requests per second</p>

          <div className="infrastructure-detail">
            <span>Maximum passing users</span>
            <strong>
              {formatNumber(capacity?.baseline_max_users, 0)}
            </strong>
          </div>

          <div className="infrastructure-detail">
            <span>Measurement status</span>
            <strong>
              {capacity?.baseline_status?.replaceAll("_", " ") ??
                "Unavailable"}
            </strong>
          </div>
        </div>

        <div className="content-card infrastructure-card">
          <div className="metric-title">
            <Gauge size={20} />
            <h3>Candidate Capacity</h3>
          </div>

          <div className="infrastructure-value">
            {formatNumber(capacity?.candidate_observed_rps)}
          </div>

          <p>Observed requests per second</p>

          <div className="infrastructure-detail">
            <span>Maximum passing users</span>
            <strong>
              {formatNumber(capacity?.candidate_max_users, 0)}
            </strong>
          </div>

          <div className="infrastructure-detail">
            <span>Measurement status</span>
            <strong>
              {capacity?.candidate_status?.replaceAll("_", " ") ??
                "Unavailable"}
            </strong>
          </div>
        </div>
      </div>

      {capacity?.verdict === "INCONCLUSIVE" && (
        <div className="infrastructure-warning">
          <AlertTriangle size={22} />

          <div>
            <h3>Capacity Measurement Inconclusive</h3>

            <p>
              {capacity.reason ??
                "A reliable capacity boundary could not be established."}
            </p>

            <small>
              A complete capacity comparison cannot be confirmed.
            </small>
          </div>
        </div>
      )}

      <div className="report-section-heading">
        <div>
          <h2>Infrastructure Cost Impact</h2>
          <p>
            Projected infrastructure cost changes before deployment
          </p>
        </div>

        <span
          className={`verdict ${
            costAvailable ? "pass" : "inconclusive"
          }`}
        >
          {costAvailable ? "ESTIMATED" : "UNAVAILABLE"}
        </span>
      </div>

      <div className="infrastructure-grid">
        <div className="content-card infrastructure-card">
          <div className="metric-title">
            <Layers size={20} />
            <h3>Replica Change</h3>
          </div>

          <div className="infrastructure-value">
            {formatNumber(impact?.additional_replicas, 0)}
          </div>

          <p>Candidate minus baseline replicas</p>
        </div>

        <div className="content-card infrastructure-card">
          <div className="metric-title">
            <DollarSign size={20} />
            <h3>Monthly Cost Change</h3>
          </div>

          <div className="infrastructure-value">
            {formatCurrency(impact?.monthly_cost_difference_usd)}
          </div>

          <p>Projected monthly difference</p>
        </div>

        <div className="content-card infrastructure-card">
          <div className="metric-title">
            <Server size={20} />
            <h3>Annual Cost Change</h3>
          </div>

          <div className="infrastructure-value">
            {formatCurrency(impact?.annual_cost_difference_usd)}
          </div>

          <p>Projected annual difference</p>
        </div>
      </div>

      {!costAvailable && (
        <div className="infrastructure-warning">
          <AlertTriangle size={22} />

          <div>
            <h3>Cost Estimation Unavailable</h3>

            <p>
              {impact?.reason ??
                "Insufficient capacity data for cost estimation."}
            </p>
          </div>
        </div>
      )}

      {costAvailable && (
        <div className="info-message">
          Cost estimates are based on measured capacity,
          expected traffic, user-provided replica pricing,
          and infrastructure scaling assumptions.
          Actual cloud billing may differ.
        </div>
      )}
    </section>
  );
}