import pytest

from engine.repository.validator import (
    validate_repository_url,
    RepositoryValidationError,
)


@pytest.mark.parametrize(
    "url",
    [
        "https://github.com/example/my-app",
        "https://github.com/example/my-app.git",
        "https://github.com/example/my-app/",
    ],
)
def test_valid_repository_urls(url):
    assert validate_repository_url(url) == (
        "https://github.com/example/my-app.git"
    )


@pytest.mark.parametrize(
    "url",
    [
        "",
        "http://github.com/example/app",
        "https://gitlab.com/example/app",
        "https://github.com.evil.com/example/app",
        "https://github.com@evil.com/example/app",
        "https://user:password@github.com/example/app",
        "https://github.com:443/example/app",
        "file:///etc/passwd",
        "/home/user/project",
        "git@github.com:example/app.git",
        "https://github.com/example/..",
        "https://github.com/example/app?token=123",
        "https://github.com/example/app#main",
        "https://github.com/example/app/tree/main",
        "https://github.com/example/%2e%2e",
        "https://github.com/example/my app",
    ],
)
def test_invalid_repository_urls(url):
    with pytest.raises(RepositoryValidationError):
        validate_repository_url(url)