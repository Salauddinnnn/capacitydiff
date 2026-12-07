import time

from fastapi import Request, Response
from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    generate_latest,
    CONTENT_TYPE_LATEST,
)


HTTP_REQUESTS = Counter(
    "capacitydiff_http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)

HTTP_LATENCY = Histogram(
    "capacitydiff_http_request_duration_seconds",
    "HTTP request duration",
    ["method", "endpoint"],
)

ACTIVE_REQUESTS = Gauge(
    "capacitydiff_active_requests",
    "Currently active HTTP requests",
)


async def metrics_middleware(
    request: Request,
    call_next,
):
    if request.url.path == "/metrics":
        return await call_next(request)

    start = time.perf_counter()
    status = 500

    ACTIVE_REQUESTS.inc()

    try:
        response = await call_next(request)
        status = response.status_code
        return response

    finally:
        duration = time.perf_counter() - start

        route = request.scope.get("route")
        endpoint = getattr(route, "path", "unmatched")

        HTTP_REQUESTS.labels(
            method=request.method,
            endpoint=endpoint,
            status=str(status),
        ).inc()

        HTTP_LATENCY.labels(
            method=request.method,
            endpoint=endpoint,
        ).observe(duration)

        ACTIVE_REQUESTS.dec()


def prometheus_metrics():
    return Response(
        content=generate_latest(),
        headers={
            "Content-Type": CONTENT_TYPE_LATEST
        },
    )


from backend.app.core import job_metrics
