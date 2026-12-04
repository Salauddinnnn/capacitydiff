import subprocess
from pathlib import Path


class LocalRepositoryError(ValueError):
    pass


def run_git(repository_path, *arguments):

    try:
        result = subprocess.run(
            [
                "git",
                "-C",
                str(repository_path),
                *arguments,
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )

        return result.stdout.strip()

    except (
        subprocess.CalledProcessError,
        subprocess.TimeoutExpired,
        OSError,
    ) as exc:
        raise LocalRepositoryError(
            f"Git operation failed: {arguments[0]}"
        ) from exc


def validate_local_repository(
    repository_path: str | Path,
) -> Path:

    path = Path(repository_path).expanduser().resolve()

    if not path.is_dir():
        raise LocalRepositoryError(
            f"Repository directory not found: {path}"
        )

    inside_worktree = run_git(
        path,
        "rev-parse",
        "--is-inside-work-tree",
    )

    if inside_worktree != "true":
        raise LocalRepositoryError(
            "Directory is not a Git working tree"
        )

    root = run_git(
        path,
        "rev-parse",
        "--show-toplevel",
    )

    return Path(root).resolve()


def resolve_local_commit(
    repository_path: str | Path,
    reference: str,
) -> str:

    if (
        not reference
        or reference.startswith("-")
        or any(char.isspace() for char in reference)
    ):
        raise LocalRepositoryError(
            "Invalid Git reference"
        )

    path = validate_local_repository(
        repository_path
    )

    commit_sha = run_git(
        path,
        "rev-parse",
        "--verify",
        "--end-of-options",
        f"{reference}^{{commit}}",
    )

    return commit_sha


def resolve_local_comparison(
    repository_path: str | Path,
    baseline_ref: str,
    candidate_ref: str,
) -> dict:

    path = validate_local_repository(
        repository_path
    )

    baseline_sha = resolve_local_commit(
        path,
        baseline_ref,
    )

    candidate_sha = resolve_local_commit(
        path,
        candidate_ref,
    )

    return {
        "source_type": "local",
        "repository_path": str(path),
        "baseline": {
            "reference": baseline_ref,
            "commit_sha": baseline_sha,
        },
        "candidate": {
            "reference": candidate_ref,
            "commit_sha": candidate_sha,
        },
        "same_commit": (
            baseline_sha == candidate_sha
        ),
    }


def export_local_commit(repository_path, commit_sha):

    import shutil
    import tempfile
    import tarfile

    from engine.repository.workspace import (
        create_repository_workspace,
    )

    repository_path = validate_local_repository(
        repository_path
    )

    commit_sha = resolve_local_commit(
        repository_path,
        commit_sha,
    )

    workspace = Path(create_repository_workspace())
    source_path = workspace / "source"

    try:
        source_path.mkdir()

        with tempfile.TemporaryFile() as archive:

            subprocess.run(
                [
                    "git",
                    "-C",
                    str(repository_path),
                    "archive",
                    "--format=tar",
                    commit_sha,
                ],
                stdout=archive,
                stderr=subprocess.PIPE,
                check=True,
                timeout=120,
            )

            archive.seek(0)

            with tarfile.open(
                fileobj=archive,
                mode="r:",
            ) as tar:
                tar.extractall(
                    path=source_path,
                    filter="data",
                )

        return {
            "workspace_id": workspace.name,
            "workspace_path": str(workspace),
            "repository_path": str(source_path),
            "commit_sha": commit_sha,
            "status": "checked_out",
        }

    except Exception:
        shutil.rmtree(workspace)
        raise


def prepare_local_comparison(
    repository_path,
    baseline_ref,
    candidate_ref,
):

    import shutil

    comparison = resolve_local_comparison(
        repository_path,
        baseline_ref,
        candidate_ref,
    )

    prepared = []

    try:
        for target in ("baseline", "candidate"):

            metadata = export_local_commit(
                comparison["repository_path"],
                comparison[target]["commit_sha"],
            )

            prepared.append(metadata)

            metadata["branch"] = (
                comparison[target]["reference"]
            )

            comparison[target].update(metadata)

        comparison["status"] = "ready"

        return comparison

    except Exception:
        for metadata in prepared:
            shutil.rmtree(
                metadata["workspace_path"],
                ignore_errors=True,
            )

        raise
