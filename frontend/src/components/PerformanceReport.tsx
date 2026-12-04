import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";

import { Activity, Cpu, Gauge, MemoryStick } from "lucide-react";

import type { ImpactReport } from "../types/analysis";
import type { MetricComparison } from "../types/report";

interface Props {
  report: ImpactReport;
}

interface PerformanceAnalysis {
  verdict?: string;
  reasons?: string[];
  comparisons?: Record<string, MetricComparison>;
}

interface RegressionAnalysis {
  performance_analysis?: PerformanceAnalysis;
}

const METRICS = [
  {
    key: "p95_latency_ms",
    label: "P95 Response Latency",
    description: "95th percentile response time",
    unit: "ms",
    multiplier: 1,
    decimals: 2,
    icon: Activity,
  },
  {
    key: "throughput_rps",
    label: "Request Throughput",
    description: "Requests processed per second",
    unit: "RPS",
    multiplier: 1,
    decimals: 2,
    icon: Gauge,
  },
  {
    key: "cpu_per_request",
    label: "CPU Time per Request",
    description: "CPU time per successful request",
    unit: "ms",
    multiplier: 1000,
    decimals: 3,
    icon: Cpu,
  },
  {
    key: "memory_per_request",
    label: "Memory Consumption",
    description: "Memory-time per successful request",
    unit: "MiB-s",
    multiplier: 1024,
    decimals: 4,
    icon: MemoryStick,
  },
];

const COLORS = {
  baseline: "#7896B0",
  candidate: "#B6A17B",
};

export default function PerformanceReport({ report }: Props) {
  const regression = report.report_data
    .regression_analysis as RegressionAnalysis | undefined;

  const performance = regression?.performance_analysis;

  const comparisons = performance?.comparisons;

  if (!comparisons) {
    return (
      <div className="content-card">
        <h2>Performance Analysis</h2>
        <p>Performance comparison data is unavailable.</p>
      </div>
    );
  }

  return (
    <section className="performance-report">
      <div className="report-section-heading">
        <div>
          <h2>Performance Analysis</h2>
          <p>Baseline versus candidate benchmark results</p>
        </div>

        <span
          className={`verdict ${
            performance?.verdict?.toLowerCase() ??
            "inconclusive"
          }`}
        >
          {performance?.verdict ?? "INCONCLUSIVE"}
        </span>
      </div>

      <div className="performance-grid">
        {METRICS.map((metric) => {
          const comparison = comparisons[metric.key];
          const Icon = metric.icon;

          if (
            !comparison ||
            typeof comparison.baseline !== "number" ||
            typeof comparison.candidate !== "number" ||
            !Number.isFinite(comparison.baseline) ||
            !Number.isFinite(comparison.candidate)
          ) {
            return (
              <div className="content-card" key={metric.key}>
                <h2>{metric.label}</h2>
                <p>Metric unavailable.</p>
              </div>
            );
          }

          const baseline =
            comparison.baseline * metric.multiplier;

          const candidate =
            comparison.candidate * metric.multiplier;

          const change = comparison.change_percent;

          const chartData = [
            {
              name: "Baseline",
              value: baseline,
              color: COLORS.baseline,
            },
            {
              name: "Candidate",
              value: candidate,
              color: COLORS.candidate,
            },
          ];

          return (
            <article
              className="content-card metric-card"
              key={metric.key}
            >
              <div className="metric-header">
                <div className="metric-title">
                  <Icon size={20} />
                  <h3>{metric.label}</h3>
                </div>

                <span
                  className={`verdict ${
                    comparison.verdict?.toLowerCase() ??
                    "inconclusive"
                  }`}
                >
                  {comparison.verdict ?? "INCONCLUSIVE"}
                </span>
              </div>

              <p className="metric-description">
                {metric.description}
              </p>

              <div className="metric-values">
                <div>
                  <span>Baseline</span>

                  <strong>
                    {baseline.toFixed(metric.decimals)}
                    <small> {metric.unit}</small>
                  </strong>
                </div>

                <div>
                  <span>Candidate</span>

                  <strong>
                    {candidate.toFixed(metric.decimals)}
                    <small> {metric.unit}</small>
                  </strong>
                </div>
              </div>

              <div className="metric-chart">
                <ResponsiveContainer
                  width="100%"
                  height="100%"
                >
                  <BarChart
                    data={chartData}
                    layout="vertical"
                    margin={{
                      top: 10,
                      right: 15,
                      bottom: 10,
                      left: 5,
                    }}
                  >
                    <CartesianGrid
                      stroke="#303030"
                      strokeDasharray="3 4"
                      horizontal={false}
                    />

                    <XAxis
                      type="number"
                      tick={{ fill: "#999999", fontSize: 10 }}
                      axisLine={false}
                      tickLine={false}
                      domain={[0, "auto"]}
                    />

                    <YAxis
                      type="category"
                      dataKey="name"
                      width={80}
                      tick={{ fill: "#b0b0b0", fontSize: 11 }}
                      axisLine={false}
                      tickLine={false}
                    />

                    <Tooltip
                      cursor={{ fill: "#ffffff08" }}
                      formatter={(value) => [
                        `${Number(value).toFixed(
                          metric.decimals
                        )} ${metric.unit}`,
                        metric.label,
                      ]}
                      contentStyle={{
                        background: "#1b1b1b",
                        border: "1px solid #444444",
                        borderRadius: "8px",
                        color: "#eeeeee",
                      }}
                      itemStyle={{ color: "#dddddd" }}
                    />

                    <Bar
                      dataKey="value"
                      barSize={24}
                      radius={[0, 4, 4, 0]}
                      animationDuration={800}
                      animationEasing="ease-out"
                    >
                      {chartData.map((entry) => (
                        <Cell
                          key={entry.name}
                          fill={entry.color}
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>

              <div className="metric-footer">
                <div>
                  <span>Change</span>

                  <strong
                    className={
                      comparison.verdict === "FAIL"
                        ? "metric-negative"
                        : comparison.verdict === "PASS"
                          ? "metric-positive"
                          : "metric-neutral"
                    }
                  >
                    {typeof change === "number" &&
                    Number.isFinite(change)
                      ? `${change > 0 ? "+" : ""}${change.toFixed(2)}%`
                      : "Unavailable"}
                  </strong>
                </div>

                <div>
                  <span>Regression threshold</span>

                  <strong>
                    {typeof comparison.threshold_percent ===
                    "number"
                      ? `${comparison.threshold_percent}%`
                      : "Unavailable"}
                  </strong>
                </div>
              </div>
            </article>
          );
        })}
      </div>

      {performance?.reasons &&
        performance.reasons.length > 0 && (
          <div className="content-card">
            <h2>Performance Findings</h2>

            <ul className="performance-findings">
              {performance.reasons.map((reason, index) => (
                <li key={index}>{reason}</li>
              ))}
            </ul>
          </div>
        )}
    </section>
  );
}