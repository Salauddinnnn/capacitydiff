import json
import sys
from unittest.mock import MagicMock

import pytest

from cli import main as cli


CONFIG = "examples/capacitydiff.yaml"


def run_cli(monkeypatch, arguments):
    monkeypatch.setattr(
        sys, "argv", ["capacitydiff", *arguments]
    )
    return cli.main()


def test_valid_config(monkeypatch):
    result = run_cli(
        monkeypatch,
        ["validate", "--config", CONFIG],
    )

    assert result == 0


def test_missing_config(monkeypatch):
    result = run_cli(
        monkeypatch,
        ["validate", "--config", "missing.yaml"],
    )

    assert result == 3


@pytest.mark.parametrize(
    "verdict,expected_code",
    [
        ("PASS", 0),
        ("FAIL", 1),
        ("INCONCLUSIVE", 2),
    ],
)
def test_analysis_verdict(
    monkeypatch, tmp_path, verdict, expected_code
):
    orchestrator = MagicMock()

    orchestrator.execute.return_value = {
        "impact_report": {
            "report_id": "test-report",
            "verdict": verdict,
        },
        "repository": {
            "repository_url": "https://github.com/test/app.git"
        },
    }

    orchestrator.cleanup_report = {
        "status": "completed"
    }

    monkeypatch.setattr(
        cli,
        "RepositoryOrchestrator",
        lambda config: orchestrator,
    )

    output = tmp_path / "report.json"

    result = run_cli(
        monkeypatch,
        [
            "analyze",
            "--config", CONFIG,
            "--output", str(output),
        ],
    )

    assert result == expected_code
    assert output.is_file()

    report = json.loads(output.read_text())

    assert report["verdict"] == verdict
    assert report["cleanup"]["status"] == "completed"

    orchestrator.execute.assert_called_once()


def test_execution_error(monkeypatch):
    orchestrator = MagicMock()

    orchestrator.execute.side_effect = RuntimeError(
        "Simulated execution failure"
    )

    monkeypatch.setattr(
        cli,
        "RepositoryOrchestrator",
        lambda config: orchestrator,
    )

    result = run_cli(
        monkeypatch,
        ["analyze", "--config", CONFIG],
    )

    assert result == 3


def test_incomplete_cleanup(monkeypatch, tmp_path):
    orchestrator = MagicMock()

    orchestrator.execute.return_value = {
        "impact_report": {
            "report_id": "test-report",
            "verdict": "PASS",
        },
        "repository": {},
    }

    orchestrator.cleanup_report = {
        "status": "partial_cleanup"
    }

    monkeypatch.setattr(
        cli,
        "RepositoryOrchestrator",
        lambda config: orchestrator,
    )

    result = run_cli(
        monkeypatch,
        [
            "analyze",
            "--config", CONFIG,
            "--output", str(tmp_path / "report.json"),
        ],
    )

    assert result == 3
