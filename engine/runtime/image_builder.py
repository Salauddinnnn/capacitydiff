import re
import subprocess
from pathlib import Path
from uuid import uuid4

from engine.repository.config import BenchmarkConfig


class ImageBuildError(RuntimeError):
    """Raised when a Docker image build fails."""


BUILD_TIMEOUT_SECONDS = 600


def build_repository_image(
    repository_path: str,
    config: BenchmarkConfig,
    target: str,
    commit_sha: str,
    build_args: dict[str, str] | None = None,
) -> dict:

    if target not in {"baseline", "candidate"}:
        raise ImageBuildError("Invalid build target.")

    if not re.fullmatch(r"[a-f0-9]{40}", commit_sha):
        raise ImageBuildError("Invalid commit SHA.")

    source_path = Path(repository_path).resolve()

    if not source_path.is_dir():
        raise ImageBuildError(
            "Repository directory does not exist."
        )

    dockerfile_path = (
        source_path / config.dockerfile
    ).resolve()

    if not dockerfile_path.is_relative_to(source_path):
        raise ImageBuildError(
            "Dockerfile is outside repository directory."
        )

    if not dockerfile_path.is_file():
        raise ImageBuildError("Dockerfile was not found.")

    image_tag = (
        f"capacitydiff-{target}:"
        f"{commit_sha[:12]}-{uuid4().hex[:8]}"
    )

    command = [
        "docker",
        "build",
        "--file", str(dockerfile_path),
        "--tag", image_tag,
        "--label", "managed-by=capacitydiff",
        "--label", f"capacitydiff.target={target}",
        "--label", f"capacitydiff.commit={commit_sha}",
    ]

    for key, value in (build_args or {}).items():
        command.extend([
            "--build-arg",
            f"{key}={value}",
        ])

    command.append(str(source_path))

    try:
        subprocess.run(
            command,
            cwd=source_path,
            capture_output=True,
            text=True,
            timeout=BUILD_TIMEOUT_SECONDS,
            check=True,
        )

    except subprocess.TimeoutExpired as exc:
        raise ImageBuildError(
            "Docker image build timed out."
        ) from exc

    except subprocess.CalledProcessError as exc:
        raise ImageBuildError(
            f"Docker build failed:\n{exc.stderr[-3000:]}"
        ) from exc

    except OSError as exc:
        raise ImageBuildError(
            "Unable to execute Docker."
        ) from exc

    return {
        "target": target,
        "image_tag": image_tag,
        "commit_sha": commit_sha,
        "repository_path": str(source_path),
        "dockerfile": config.dockerfile,
        "status": "built",
    }