import subprocess
from pathlib import Path

import pytest
import yaml

from cli.config_loader import (
    load_config,
    ConfigurationError,
)

from engine.repository.local_source import (
    validate_local_repository,
    resolve_local_commit,
    prepare_local_comparison,
    LocalRepositoryError,
)

from engine.runtime.cleanup import remove_workspace


@pytest.fixture
def repository(tmp_path):

    def git(*args):
        subprocess.run(
            ["git", "-C", str(tmp_path), *args],
            check=True,
            capture_output=True,
        )

    git("init", "-b", "main")
    git("config", "user.email", "test@example.com")
    git("config", "user.name", "Test User")

    source = tmp_path / "app.py"
    source.write_text("version = 1\n")

    git("add", ".")
    git("commit", "-m", "baseline")

    git("checkout", "-b", "candidate")

    source.write_text("version = 2\n")

    git("add", ".")
    git("commit", "-m", "candidate")

    return tmp_path


def test_valid_repository(repository):
    assert validate_local_repository(repository) == repository.resolve()


def test_invalid_repository(tmp_path):
    with pytest.raises(LocalRepositoryError):
        validate_local_repository(tmp_path / "missing")


def test_commit_resolution(repository):
    baseline = resolve_local_commit(repository, "main")
    candidate = resolve_local_commit(repository, "candidate")

    assert baseline != candidate
    assert len(baseline) == 40


def test_invalid_reference(repository):
    with pytest.raises(LocalRepositoryError):
        resolve_local_commit(repository, "--help")


def test_workspace_contents(repository):

    result = prepare_local_comparison(
        repository, "main", "candidate"
    )

    try:
        baseline = Path(result["baseline"]["repository_path"])
        candidate = Path(result["candidate"]["repository_path"])

        assert (baseline / "app.py").read_text() == "version = 1\n"
        assert (candidate / "app.py").read_text() == "version = 2\n"

        assert not (baseline / ".git").exists()
        assert not (candidate / ".git").exists()

        assert (repository / "app.py").read_text() == "version = 2\n"

    finally:
        for target in ("baseline", "candidate"):
            remove_workspace(result[target]["workspace_path"])


def test_local_configuration():
    config = load_config("examples/capacitydiff-local.yaml")

    assert config.benchmark.source == "local"
    assert config.benchmark.repository_url is None
    assert config.benchmark.local_repository_path


def test_missing_local_path(tmp_path):
    data = yaml.safe_load(
        Path("examples/capacitydiff-local.yaml").read_text()
    )

    del data["repository"]["path"]

    path = tmp_path / "invalid.yaml"
    path.write_text(yaml.safe_dump(data))

    with pytest.raises(ConfigurationError):
        load_config(path)


def test_remote_configuration_compatibility():
    config = load_config("examples/capacitydiff.yaml")

    assert config.benchmark.source == "remote"
    assert config.benchmark.repository_url
