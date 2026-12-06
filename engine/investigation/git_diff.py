import subprocess
import os
import re
from pathlib import Path


def analyze_git_diff(
    repository_path: str,
    baseline_sha: str,
    candidate_sha: str,
    alternate_repository_path: str | None = None
) -> dict:

    repository = Path(repository_path).resolve()

    for sha in (baseline_sha, candidate_sha):
        if not re.fullmatch(r"[a-f0-9]{40}", sha):
            raise ValueError("Invalid commit SHA")

    environment = os.environ.copy()

    if alternate_repository_path:
        objects = (
            Path(alternate_repository_path).resolve()
            / ".git" / "objects"
        )

        if not objects.is_dir():
            raise ValueError("Alternate Git objects unavailable")

        environment["GIT_ALTERNATE_OBJECT_DIRECTORIES"] = str(objects)

    result = subprocess.run(
        [
            "git",
            "-C", str(repository),
            "diff",
            "--no-ext-diff",
            "--no-renames",
            "--numstat",
            "-z",
            baseline_sha,
            candidate_sha,
            "--"
        ],
        env=environment,
        capture_output=True,
        text=True,
        timeout=60,
        check=True
    )

    files = []

    for entry in result.stdout.split("\0"):
        if not entry:
            continue

        parts = entry.split("\t", 2)

        if len(parts) != 3:
            continue

        added, removed, filename = parts

        files.append({
            "file": filename,
            "lines_added": int(added) if added.isdigit() else None,
            "lines_removed": int(removed) if removed.isdigit() else None,
            "binary": added == "-" or removed == "-",
            "source_code": filename.endswith(
                (".py", ".js", ".ts", ".tsx", ".java", ".go")
            )
        })

    return {
        "baseline_sha": baseline_sha,
        "candidate_sha": candidate_sha,
        "changed_files": len(files),
        "total_lines_added": sum(
            f["lines_added"] or 0 for f in files
        ),
        "total_lines_removed": sum(
            f["lines_removed"] or 0 for f in files
        ),
        "files": files,
        "source_files": [
            f["file"] for f in files if f["source_code"]
        ]
    }
