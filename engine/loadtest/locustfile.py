import os
import gevent
import json
import time

from locust import (
    HttpUser,
    task,
    constant_pacing,
    events,
)


WARMUP_SECONDS = int(
    os.getenv("WARMUP_SECONDS", "10")
)

BENCHMARK_ENDPOINT = os.getenv(
    "BENCHMARK_ENDPOINT", "/calculate"
)

EXPECTED_STATUS_CODE = int(
    os.getenv("EXPECTED_STATUS_CODE", "200")
)

VALIDATE_DEMO_RESPONSE = (
    os.getenv("VALIDATE_DEMO_RESPONSE", "true").lower()
    == "true"
)

measurement_started = False


@events.spawning_complete.add_listener
def on_spawning_complete(user_count, **kwargs):

    def warmup():

        global measurement_started

        print("Warm-up started", flush=True)

        gevent.sleep(WARMUP_SECONDS)

        from locust.runners import STATE_RUNNING

        if environment.runner.state == STATE_RUNNING:

            environment.stats.reset_all()

            measurement_started = True

            print(
                f"MEASUREMENT_START={time.monotonic()}",
                flush=True,
            )

    gevent.spawn(warmup)


@events.init.add_listener
def on_locust_init(environment_instance=None, **kwargs):

    global environment

    environment = kwargs.get(
        "environment",
        environment_instance,
    )


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):

    if not measurement_started:
        print(
            "Measurement did not start",
            flush=True,
        )
        return

    print(
        f"MEASUREMENT_END={time.monotonic()}",
        flush=True,
    )

    stats = environment.stats.total

    final_stats = {
        "total_requests": stats.num_requests,
        "failed_requests": stats.num_failures,
        "avg_latency_ms": stats.avg_response_time,
        "p95_latency_ms": (
            stats.get_response_time_percentile(0.95)
        ),
        "p99_latency_ms": (
            stats.get_response_time_percentile(0.99)
        ),
    }

    print(
        "FINAL_STATS=" + json.dumps(final_stats),
        flush=True,
    )


class CapacityDiffUser(HttpUser):

    wait_time = constant_pacing(1)

    @task
    def benchmark_request(self):

        with self.client.get(
            BENCHMARK_ENDPOINT,
            name=BENCHMARK_ENDPOINT,
            catch_response=True,
            timeout=5,
            allow_redirects=False,
        ) as response:

            if response.status_code != EXPECTED_STATUS_CODE:

                response.failure(
                    f"HTTP status: {response.status_code}"
                )

                return

            if VALIDATE_DEMO_RESPONSE:

                try:
                    data = response.json()

                    if (
                        not isinstance(data, dict)
                        or data.get("result") != 5000050000
                    ):
                        response.failure(
                            "Incorrect calculation result"
                        )
                        return

                except ValueError:

                    response.failure(
                        "Invalid JSON response"
                    )
                    return

            response.success()