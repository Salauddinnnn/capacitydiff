import shutil
import re
import docker

from pathlib import Path
from docker.errors import NotFound

from engine.repository.workspace import WORKSPACE_ROOT
from engine.runtime.container_manager import remove_container


class CleanupError(RuntimeError):
    pass


def remove_image(image_tag):

    client = docker.from_env(timeout=60)

    try:

        try:
            image = client.images.get(image_tag)

        except NotFound:
            return {"status": "already_removed"}

        if image.labels.get("managed-by") != "capacitydiff":
            raise CleanupError(
                "Refusing to remove unmanaged image"
            )

        if not re.fullmatch(
            r"capacitydiff-(baseline|candidate):"
            r"[a-f0-9]{12}-[a-f0-9]{8}",
            image_tag,
        ):
            raise CleanupError(
                "Invalid temporary image tag"
            )

        client.images.remove(
            image=image_tag,
            force=False,
            noprune=True,
        )

        return {"status": "removed"}

    finally:
        client.close()


def remove_workspace(workspace_path):

    root = WORKSPACE_ROOT.resolve()

    path = Path(workspace_path)

    if path.is_symlink():
        raise CleanupError(
            "Workspace cannot be a symbolic link"
        )

    path = path.resolve()

    if (
        path.parent != root
        or not re.fullmatch(r"[a-f0-9]{32}", path.name)
    ):
        raise CleanupError(
            "Refusing to remove invalid workspace"
        )

    if not path.exists():
        return {"status": "already_removed"}

    shutil.rmtree(path)

    return {"status": "removed"}


def cleanup_resources(
    containers,
    images,
    workspaces,
):

    report = {
        "containers": [],
        "images": [],
        "workspaces": [],
        "errors": [],
    }

    resources = [
        ("containers", containers, remove_container),
        ("images", images, remove_image),
        ("workspaces", workspaces, remove_workspace),
    ]

    for category, references, operation in resources:

        for reference in references:

            try:

                result = operation(reference)

                report[category].append({
                    "resource": reference,
                    **result,
                })

            except Exception as exc:

                report["errors"].append({
                    "category": category,
                    "resource": reference,
                    "error": str(exc),
                })

    report["status"] = (
        "partial_cleanup"
        if report["errors"]
        else "completed"
    )

    return report
