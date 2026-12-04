import os
import shutil
import subprocess

from pathlib import Path

from engine.repository.validator import validate_repository_url
from engine.repository.workspace import create_repository_workspace


class GitOperationError(RuntimeError):
    """Raised when a Git operation fails."""


CLONE_TIMEOUT_SECONDS = 180


def clone_repository(repository_url: str) -> dict:
    validated_url = validate_repository_url(repository_url)

    if shutil.which("git") is None:
        raise GitOperationError("Git is not installed.")

    workspace = create_repository_workspace()

    repository_path = workspace / "source"

    environment = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": str(workspace),
        "XDG_CONFIG_HOME": str(workspace),
        "LANG": "C.UTF-8",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_ALLOW_PROTOCOL": "https",
        "GIT_LFS_SKIP_SMUDGE": "1",
    }

    command = [
        "git",
        "-c", "http.followRedirects=false",
        "-c", "credential.helper=",
        "-c", "core.hooksPath=/dev/null",
        "clone",
        "--depth", "1",
        "--no-tags",
        "--no-recurse-submodules",
        "--no-checkout",
        "--",
        validated_url,
        str(repository_path),
    ]

    try:
        subprocess.run(
            command,
            cwd=workspace,
            env=environment,
            capture_output=True,
            text=True,
            timeout=CLONE_TIMEOUT_SECONDS,
            check=True,
        )

    except subprocess.TimeoutExpired as exc:
        shutil.rmtree(workspace, ignore_errors=True)

        raise GitOperationError(
            "Repository cloning exceeded the timeout."
        ) from exc

    except subprocess.CalledProcessError as exc:
        shutil.rmtree(workspace, ignore_errors=True)

        raise GitOperationError(
            "Unable to clone repository. "
            "Verify that it exists and is publicly accessible."
        ) from exc

    except OSError as exc:
        shutil.rmtree(workspace, ignore_errors=True)

        raise GitOperationError(
            "Unable to execute Git."
        ) from exc

    return {
        "repository_url": validated_url,
        "workspace_id": workspace.name,
        "workspace_path": str(workspace),
        "repository_path": str(repository_path),
        "status": "cloned",
    }
def list_remote_branches(repository_url: str) -> list[dict]:
    validated_url = validate_repository_url(repository_url)

    environment = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "LANG": "C.UTF-8",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_ALLOW_PROTOCOL": "https",
    }

    command = [
        "git",
        "-c", "http.followRedirects=false",
        "-c", "credential.helper=",
        "ls-remote",
        "--heads",
        "--",
        validated_url,
    ]

    try:
        result = subprocess.run(
            command,
            env=environment,
            cwd="/",
            capture_output=True,
            text=True,
            timeout=60,
            check=True,
        )

    except subprocess.TimeoutExpired as exc:
        raise GitOperationError(
            "Branch discovery timed out."
        ) from exc

    except (subprocess.CalledProcessError, OSError) as exc:
        raise GitOperationError(
            "Unable to retrieve repository branches."
        ) from exc

    branches = []

    for line in result.stdout.splitlines():
        parts = line.split("\t", 1)

        if len(parts) != 2:
            continue

        commit_sha, reference = parts

        if not reference.startswith("refs/heads/"):
            continue

        branch_name = reference.removeprefix("refs/heads/")

        branches.append({
            "branch": branch_name,
            "commit_sha": commit_sha,
        })

    return sorted(
        branches,
        key=lambda item: item["branch"],
    )


def resolve_branch_commit(
    repository_url: str,
    branch_name: str,
) -> str:
    branches = list_remote_branches(repository_url)

    for branch in branches:
        if branch["branch"] == branch_name:
            return branch["commit_sha"]

    raise GitOperationError(
        f"Branch '{branch_name}' was not found."
    )


def resolve_comparison_refs(
    repository_url: str,
    baseline_branch: str,
    candidate_branch: str,
) -> dict:
    validated_url = validate_repository_url(repository_url)

    branches = {
        item["branch"]: item["commit_sha"]
        for item in list_remote_branches(validated_url)
    }

    if baseline_branch not in branches:
        raise GitOperationError(
            f"Baseline branch '{baseline_branch}' was not found."
        )

    if candidate_branch not in branches:
        raise GitOperationError(
            f"Candidate branch '{candidate_branch}' was not found."
        )

    baseline_sha = branches[baseline_branch]
    candidate_sha = branches[candidate_branch]

    return {
        "repository_url": validated_url,
        "baseline": {
            "branch": baseline_branch,
            "commit_sha": baseline_sha,
        },
        "candidate": {
            "branch": candidate_branch,
            "commit_sha": candidate_sha,
        },
        "same_commit": baseline_sha == candidate_sha,
    }
def checkout_commit(
    repository_url: str,
    commit_sha: str,
) -> dict:
    import re

    validated_url = validate_repository_url(repository_url)

    if not re.fullmatch(r"[a-fA-F0-9]{40}", commit_sha):
        raise GitOperationError("Invalid commit SHA.")

    commit_sha = commit_sha.lower()

    result = clone_repository(validated_url)

    workspace = Path(result["workspace_path"])
    repository_path = Path(result["repository_path"])

    environment = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": str(workspace),
        "XDG_CONFIG_HOME": str(workspace),
        "LANG": "C.UTF-8",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_ALLOW_PROTOCOL": "https",
        "GIT_LFS_SKIP_SMUDGE": "1",
    }

    def run_git(arguments: list[str]) -> str:
        command = [
            "git",
            "-c", "http.followRedirects=false",
            "-c", "credential.helper=",
            "-c", "core.hooksPath=/dev/null",
            *arguments,
        ]

        response = subprocess.run(
            command,
            cwd=repository_path,
            env=environment,
            capture_output=True,
            text=True,
            timeout=180,
            check=True,
        )

        return response.stdout.strip()

    try:
        run_git([
            "fetch",
            "--depth", "1",
            "--no-tags",
            "--no-recurse-submodules",
            "origin",
            commit_sha,
        ])

        run_git([
            "checkout",
            "--detach",
            commit_sha,
        ])

        actual_sha = run_git([
            "rev-parse",
            "HEAD",
        ])

        if actual_sha != commit_sha:
            raise GitOperationError(
                "Checked-out commit does not match requested commit."
            )

        return {
            **result,
            "commit_sha": actual_sha,
            "status": "checked_out",
        }

    except (
        subprocess.TimeoutExpired,
        subprocess.CalledProcessError,
        OSError,
        GitOperationError,
    ) as exc:
        shutil.rmtree(workspace, ignore_errors=True)

        raise GitOperationError(
            "Unable to checkout the requested commit."
        ) from exc
def prepare_comparison(
    repository_url: str,
    baseline_branch: str,
    candidate_branch: str,
) -> dict:
    references = resolve_comparison_refs(
        repository_url,
        baseline_branch,
        candidate_branch,
    )

    baseline = None
    candidate = None

    try:
        baseline = checkout_commit(
            references["repository_url"],
            references["baseline"]["commit_sha"],
        )

        candidate = checkout_commit(
            references["repository_url"],
            references["candidate"]["commit_sha"],
        )

        return {
            "repository_url": references["repository_url"],
            "baseline": {
                **baseline,
                "branch": baseline_branch,
            },
            "candidate": {
                **candidate,
                "branch": candidate_branch,
            },
            "same_commit": references["same_commit"],
            "status": "ready",
        }

    except Exception:
        for repository in (baseline, candidate):
            if repository:
                shutil.rmtree(
                    repository["workspace_path"],
                    ignore_errors=True,
                )

        raise