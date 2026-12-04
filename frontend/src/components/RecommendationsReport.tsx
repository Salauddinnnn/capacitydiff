import {
  Lightbulb,
  Cpu,
  Activity,
  MemoryStick,
  Server,
  ArrowRight,
} from "lucide-react";

import type { ImpactReport } from "../types/analysis";
import type { Recommendation } from "../types/report";

interface Props {
  report: ImpactReport;
}

function getCategoryIcon(category: string) {
  switch (category.toUpperCase()) {
    case "CPU":
      return Cpu;

    case "LATENCY":
      return Activity;

    case "MEMORY":
      return MemoryStick;

    case "CAPACITY":
    case "INFRASTRUCTURE":
      return Server;

    default:
      return Lightbulb;
  }
}

export default function RecommendationsReport({
  report,
}: Props) {
  const rawRecommendations =
    report.report_data.recommendations;

  const recommendations = Array.isArray(rawRecommendations)
    ? (rawRecommendations as Recommendation[])
    : [];

  return (
    <section className="recommendations-report">
      <div className="report-section-heading">
        <div>
          <h2>Optimization Recommendations</h2>

          <p>
            Actionable findings based on benchmark results
          </p>
        </div>

        <span className="recommendation-count">
          {recommendations.length} Findings
        </span>
      </div>

      {recommendations.length === 0 && (
        <div className="content-card">
          <Lightbulb size={24} />

          <h3>No Recommendations Available</h3>

          <p>
            No optimization recommendations were generated
            for this analysis.
          </p>
        </div>
      )}

      {recommendations.map((item, index) => {
        const Icon = getCategoryIcon(item.category);

        return (
          <article
            className="content-card recommendation-card"
            key={`${item.category}-${index}`}
          >
            <div className="recommendation-header">
              <div className="recommendation-category">
                <div className="recommendation-icon">
                  <Icon size={22} />
                </div>

                <div>
                  <span>{item.category}</span>
                  <h3>{item.issue}</h3>
                </div>
              </div>

              <span
                className={`priority-label ${item.priority.toLowerCase()}`}
              >
                {item.priority} PRIORITY
              </span>
            </div>

            <div className="recommendation-action">
              <ArrowRight size={18} />

              <div>
                <span>Recommended Action</span>
                <p>{item.recommendation}</p>
              </div>
            </div>
          </article>
        );
      })}

      <div className="info-message">
        Recommendations are generated using benchmark-based
        rules. They identify areas for investigation, not
        confirmed root causes.
      </div>
    </section>
  );
}