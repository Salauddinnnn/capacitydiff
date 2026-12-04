import time

from urllib.request import (
    Request,
    build_opener,
    HTTPRedirectHandler,
    ProxyHandler,
)
from urllib.error import URLError

from engine.repository.config import BenchmarkConfig


class HealthCheckError(RuntimeError):
    pass


class NoRedirectHandler(HTTPRedirectHandler):

    def redirect_request(
        self, req, fp, code, msg, headers, newurl
    ):
        return None


def wait_for_application(
    host_port: int,
    config: BenchmarkConfig,
):

    if not 1 <= host_port <= 65535:
        raise ValueError("Invalid host port")

    health_url = (
        f"http://127.0.0.1:{host_port}"
        f"{config.health_endpoint}"
    )

    started_at = time.monotonic()

    deadline = (
        started_at + config.startup_timeout_seconds
    )

    attempts = 0
    last_error = None

    opener = build_opener(
        ProxyHandler({}),
        NoRedirectHandler(),
    )

    while time.monotonic() < deadline:

        attempts += 1

        remaining = deadline - time.monotonic()

        try:

            request = Request(
                health_url,
                method="GET",
                headers={
                    "User-Agent": "CapacityDiff-HealthCheck"
                },
            )

            with opener.open(
                request,
                timeout=min(3, remaining),
            ) as response:

                if 200 <= response.status < 300:

                    return {
                        "health_url": health_url,
                        "status": "healthy",
                        "status_code": response.status,
                        "attempts": attempts,
                        "readiness_seconds": round(
                            time.monotonic() - started_at,
                            3,
                        ),
                    }

        except (URLError, OSError) as exc:
            last_error = str(exc)

        remaining = deadline - time.monotonic()

        if remaining > 0:
            time.sleep(min(2, remaining))

    raise HealthCheckError(
        f"Application failed readiness checks after "
        f"{config.startup_timeout_seconds} seconds. "
        f"Attempts: {attempts}. "
        f"Last error: {last_error}"
    )
