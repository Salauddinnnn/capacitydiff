import re
from urllib.parse import urlsplit


class RepositoryValidationError(ValueError):
    """Raised when a repository URL is invalid."""


OWNER_PATTERN = re.compile(
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?"
)

REPOSITORY_PATTERN = re.compile(
    r"[A-Za-z0-9_.-]{1,100}"
)


def validate_repository_url(url: str) -> str:
    if not isinstance(url, str) or not url.strip():
        raise RepositoryValidationError(
            "Repository URL is required."
        )

    url = url.strip()

    if any(character.isspace() for character in url):
        raise RepositoryValidationError(
            "Repository URL must not contain whitespace."
        )

    try:
        parsed = urlsplit(url)
    except ValueError as exc:
        raise RepositoryValidationError(
            "Invalid repository URL."
        ) from exc

    if parsed.scheme != "https":
        raise RepositoryValidationError(
            "Only HTTPS repository URLs are supported."
        )

    if parsed.netloc.lower() != "github.com":
        raise RepositoryValidationError(
            "Only github.com repositories are supported."
        )

    if parsed.query or parsed.fragment:
        raise RepositoryValidationError(
            "Query parameters and fragments are not allowed."
        )

    path = parsed.path.removesuffix("/")
    parts = path.split("/")

    if len(parts) != 3 or parts[0] != "":
        raise RepositoryValidationError(
            "Expected URL format: https://github.com/owner/repository"
        )

    owner = parts[1]
    repository = parts[2].removesuffix(".git")

    if not OWNER_PATTERN.fullmatch(owner):
        raise RepositoryValidationError(
            "Invalid GitHub repository owner."
        )

    if not REPOSITORY_PATTERN.fullmatch(repository):
        raise RepositoryValidationError(
            "Invalid repository name."
        )

    if repository in {".", ".."}:
        raise RepositoryValidationError(
            "Invalid repository name."
        )

    return f"https://github.com/{owner}/{repository}.git"