import { useState } from "react";
import type { ImpactReport } from "../types/analysis";

interface Scenario {
  growth_multiplier: number;
  expected_rps: number;
  baseline_replicas: number;
  candidate_replicas: number;
  additional_replicas: number;
  baseline_monthly_cost_usd: number;
  candidate_monthly_cost_usd: number;
  monthly_cost_difference_usd: number;
  annual_cost_difference_usd: number;
}

interface Simulation {
  status: string;
  reason?: string;
  scenarios: Scenario[];
}

const money = (value: number) =>
  value.toLocaleString("en-US", {
    style: "currency",
    currency: "USD",
  });

export default function TrafficSimulation({
  report,
}: {
  report: ImpactReport;
}) {
  const [index, setIndex] = useState(0);

  const data = report.report_data
    .traffic_simulation as Simulation | undefined;

  if (!data) return null;

  if (
    data.status !== "completed" ||
    !data.scenarios.length
  ) {
    return (
      <section className="simulation-panel">
        <h2>Traffic Growth Simulator</h2>
        <p>{data.reason ?? "Simulation unavailable"}</p>
      </section>
    );
  }

  const selected = data.scenarios[index];

  const maximumCost = Math.max(
    selected.baseline_monthly_cost_usd,
    selected.candidate_monthly_cost_usd,
    1
  );

  return (
    <section className="simulation-panel">
      <h2>Traffic Growth Simulator</h2>

      <p className="simulation-muted">
        Projected infrastructure requirements under future traffic.
      </p>

      <div className="simulation-control">
        <label htmlFor="traffic-growth">
          Traffic growth: {selected.growth_multiplier}x
        </label>

        <strong>
          {selected.expected_rps.toLocaleString()} RPS
        </strong>
      </div>

      <input
        id="traffic-growth"
        type="range"
        min={0}
        max={data.scenarios.length - 1}
        step={1}
        value={index}
        onChange={(event) =>
          setIndex(Number(event.target.value))
        }
        className="simulation-slider"
      />

      <div className="simulation-labels">
        {data.scenarios.map((scenario) => (
          <span key={scenario.growth_multiplier}>
            {scenario.growth_multiplier}x
          </span>
        ))}
      </div>

      <div className="simulation-stats">
        <div>
          <span>Baseline Replicas</span>
          <strong>{selected.baseline_replicas}</strong>
        </div>

        <div>
          <span>Candidate Replicas</span>
          <strong>{selected.candidate_replicas}</strong>
        </div>

        <div>
          <span>Monthly Cost Difference</span>
          <strong>
            {money(selected.monthly_cost_difference_usd)}
          </strong>
        </div>

        <div>
          <span>Annual Cost Difference</span>
          <strong>
            {money(selected.annual_cost_difference_usd)}
          </strong>
        </div>
      </div>

      <h3>Monthly Cost Comparison</h3>

      <div className="simulation-bar-label">
        <span>Baseline</span>
        <strong>
          {money(selected.baseline_monthly_cost_usd)}
        </strong>
      </div>

      <div className="simulation-track">
        <div
          className="simulation-baseline"
          style={{
            width: `${
              selected.baseline_monthly_cost_usd
              / maximumCost * 100
            }%`,
          }}
        />
      </div>

      <div className="simulation-bar-label">
        <span>Candidate</span>
        <strong>
          {money(selected.candidate_monthly_cost_usd)}
        </strong>
      </div>

      <div className="simulation-track">
        <div
          className="simulation-candidate"
          style={{
            width: `${
              selected.candidate_monthly_cost_usd
              / maximumCost * 100
            }%`,
          }}
        />
      </div>

      <h3>All Growth Scenarios</h3>

      <div className="simulation-table-wrapper">
        <table className="simulation-table">
          <thead>
            <tr>
              <th>Growth</th>
              <th>Traffic</th>
              <th>Old Replicas</th>
              <th>New Replicas</th>
              <th>Old Cost/mo</th>
              <th>New Cost/mo</th>
              <th>Difference/mo</th>
            </tr>
          </thead>

          <tbody>
            {data.scenarios.map((scenario) => (
              <tr key={scenario.growth_multiplier}>
                <td>{scenario.growth_multiplier}x</td>
                <td>
                  {scenario.expected_rps.toLocaleString()}
                </td>
                <td>{scenario.baseline_replicas}</td>
                <td>{scenario.candidate_replicas}</td>
                <td>
                  {money(scenario.baseline_monthly_cost_usd)}
                </td>
                <td>
                  {money(scenario.candidate_monthly_cost_usd)}
                </td>
                <td>
                  {money(scenario.monthly_cost_difference_usd)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <p className="simulation-muted">
        Estimates assume linear replica scaling, measured
        capacity estimates, user-provided pricing and
        730 hours per month. Actual cloud costs and
        production capacity may differ.
      </p>
    </section>
  );
}
