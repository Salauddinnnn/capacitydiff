from engine.investigation.analyzer import (
    investigate_regression
)
from engine.investigation.git_diff import (
    analyze_git_diff
)


def generate_investigation_report(
    regression_report: dict,
    repository_path: str | None = None,
    baseline_sha: str | None = None,
    candidate_sha: str | None = None,
    alternate_repository_path: str | None = None
) -> dict:

    investigation = investigate_regression(
        regression_report
    )

    investigation["code_changes"] = None
    investigation["code_analysis_status"] = "unavailable"

    if repository_path and baseline_sha and candidate_sha:
        try:
            changes = analyze_git_diff(
                repository_path,
                baseline_sha,
                candidate_sha,
                alternate_repository_path
            )

            investigation["code_changes"] = changes
            investigation["code_analysis_status"] = "completed"

            for finding in investigation["findings"]:
                finding["files_to_review"] = (
                    changes["source_files"]
                )

        except Exception as exc:
            investigation["code_analysis_status"] = "failed"
            investigation["code_analysis_error"] = str(exc)

    investigation["limitations"].append(
        "Changed files are review candidates, not proven causes."
    )

    return investigation
