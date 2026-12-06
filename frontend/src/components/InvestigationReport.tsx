import type { ImpactReport } from "../types/analysis";

interface Finding {
  metric: string;
  title: string;
  suspected_cause: string;
  confidence: string;
  recommendation: string;
  files_to_review?: string[];
  evidence: {
    baseline: number | null;
    candidate: number | null;
    change_percent: number;
    threshold_percent: number;
  };
}

interface Investigation {
  status: string;
  investigation_type: string;
  total_findings: number;
  findings: Finding[];
  code_analysis_status: string;
  code_changes?: {
    changed_files: number;
    total_lines_added: number;
    total_lines_removed: number;
    source_files: string[];
  } | null;
  limitations: string[];
}

export default function InvestigationReport({
  report,
}: {
  report: ImpactReport;
}) {
  const data = report.report_data
    .regression_investigation as Investigation | undefined;

  if (!data) return null;

  return (
    <section className="investigation-panel">
      <h2>Regression Investigation</h2>

      <p className="investigation-muted">
        Evidence-based performance investigation
      </p>

      <div className="investigation-summary">
        <div>
          <span>Suspected Issues</span>
          <strong>{data.total_findings}</strong>
        </div>

        <div>
          <span>Changed Files</span>
          <strong>
            {data.code_changes?.changed_files ?? "Unavailable"}
          </strong>
        </div>

        <div>
          <span>Analysis Method</span>
          <strong>Rule-based</strong>
        </div>
      </div>

      {data.findings.length === 0 && (
        <p>
          No metric-level regression findings were generated.
          This does not guarantee healthy performance.
        </p>
      )}

      {data.findings.map((finding) => (
        <article
          className="investigation-finding"
          key={finding.metric}
        >
          <h3>{finding.title}</h3>

          <p>
            <b>Suspected cause:</b>{" "}
            {finding.suspected_cause}
          </p>

          <p>
            <b>Measured change:</b>{" "}
            {finding.evidence.change_percent.toFixed(2)}%
          </p>

          <p>
            <b>Regression threshold:</b>{" "}
            {finding.evidence.threshold_percent}%
          </p>

          <p>
            <b>Recommended action:</b>{" "}
            {finding.recommendation}
          </p>

          {!!finding.files_to_review?.length && (
            <div>
              <b>Files to investigate:</b>

              {finding.files_to_review.map((file) => (
                <code
                  className="investigation-file"
                  key={file}
                >
                  {file}
                </code>
              ))}
            </div>
          )}
        </article>
      ))}

      <h3>Code Change Summary</h3>

      {data.code_changes ? (
        <>
          <p>
            {data.code_changes.changed_files} files changed
            {" · "}
            +{data.code_changes.total_lines_added} lines
            {" · "}
            -{data.code_changes.total_lines_removed} lines
          </p>

          {data.code_changes.source_files.map((file) => (
            <code
              className="investigation-file"
              key={file}
            >
              {file}
            </code>
          ))}
        </>
      ) : (
        <p>
          Code comparison: {data.code_analysis_status}
        </p>
      )}

      <div className="investigation-muted">
        {data.limitations.map((item) => (
          <p key={item}>{item}</p>
        ))}
      </div>
    </section>
  );
}
