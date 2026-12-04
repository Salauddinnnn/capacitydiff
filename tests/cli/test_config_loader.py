from pathlib import Path

import pytest
import yaml

from cli.config_loader import (
    load_config,
    ConfigurationError,
)


EXAMPLE_CONFIG = (
    Path(__file__).resolve().parents[2]
    / "examples"
    / "capacitydiff.yaml"
)


@pytest.fixture
def config_data():
    return yaml.safe_load(
        EXAMPLE_CONFIG.read_text()
    )


def save_config(tmp_path, data):
    path = tmp_path / "capacitydiff.yaml"
    path.write_text(yaml.safe_dump(data))
    return path


def test_valid_configuration():
    config = load_config(EXAMPLE_CONFIG)

    assert config.benchmark.baseline_branch == "main"
    assert config.benchmark.candidate_branch == "candidate"
    assert config.benchmark.virtual_users == 20
    assert config.infrastructure.expected_rps == 1000


def test_missing_file(tmp_path):
    with pytest.raises(ConfigurationError):
        load_config(tmp_path / "missing.yaml")


def test_invalid_yaml(tmp_path):
    path = tmp_path / "invalid.yaml"
    path.write_text("repository: [invalid")

    with pytest.raises(ConfigurationError):
        load_config(path)


@pytest.mark.parametrize(
    "section,field,value",
    [
        ("repository", "url", "https://example.com/repo"),
        ("application", "port", 70000),
        ("application", "dockerfile", "../Dockerfile"),
        ("benchmark", "endpoint", "https://example.com"),
        ("benchmark", "virtual_users", 0),
        ("benchmark", "virtual_users", 500),
        ("benchmark", "duration_seconds", 0),
        ("benchmark", "repetitions", 1),
        ("benchmark", "http_method", "POST"),
        ("resources", "cpu_limit", -1),
        ("resources", "memory_limit_mb", 0),
        ("thresholds", "p95_latency_ms", -10),
        ("thresholds", "failure_rate_percent", 101),
        ("infrastructure", "expected_rps", 0),
        ("infrastructure", "hourly_replica_cost", -1),
        ("infrastructure", "utilization", 1.5),
    ],
)
def test_invalid_values(
    tmp_path, config_data, section, field, value
):
    config_data[section][field] = value

    with pytest.raises(ConfigurationError):
        load_config(save_config(tmp_path, config_data))


def test_unknown_section(tmp_path, config_data):
    config_data["unknown"] = {}

    with pytest.raises(ConfigurationError):
        load_config(save_config(tmp_path, config_data))


def test_unknown_field(tmp_path, config_data):
    config_data["benchmark"]["unknown"] = 123

    with pytest.raises(ConfigurationError):
        load_config(save_config(tmp_path, config_data))


def test_missing_section(tmp_path, config_data):
    del config_data["repository"]

    with pytest.raises(ConfigurationError):
        load_config(save_config(tmp_path, config_data))


def test_invalid_version(tmp_path, config_data):
    config_data["version"] = 99

    with pytest.raises(ConfigurationError):
        load_config(save_config(tmp_path, config_data))
