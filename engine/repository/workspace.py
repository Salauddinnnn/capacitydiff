from pathlib import Path
from uuid import uuid4


PROJECT_ROOT = Path(__file__).resolve().parents[2]

WORKSPACE_ROOT = PROJECT_ROOT / "workspaces" / "repositories"


def create_repository_workspace() -> Path:
    WORKSPACE_ROOT.mkdir(parents=True, exist_ok=True)

    workspace_id = uuid4().hex

    workspace = WORKSPACE_ROOT / workspace_id

    workspace.mkdir(exist_ok=False, mode=0o700)

    return workspace