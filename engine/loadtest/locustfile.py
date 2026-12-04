import gevent
import json
import time
from locust import HttpUser, task, constant_pacing, events
WARMUP_SECONDS = 10


@events.spawning_complete.add_listener
def on_spawning_complete(user_count, **kwargs):

    def warmup():

        print("Warm-up started", flush=True)

        gevent.sleep(WARMUP_SECONDS)

        from locust.runners import STATE_RUNNING

        if environment.runner.state == STATE_RUNNING:

            environment.stats.reset_all()

            print(
                f"MEASUREMENT_START={time.monotonic()}",
                flush=True,
            )

    gevent.spawn(warmup)


@events.init.add_listener
def on_locust_init(environment_instance=None, **kwargs):
    global environment
    environment = kwargs.get("environment", environment_instance)

@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):

    print(
        f"MEASUREMENT_END={time.monotonic()}",
        flush=True,
    )

    stats = environment.stats.total

    final_stats = {
        "total_requests": stats.num_requests,
        "failed_requests": stats.num_failures,
        "avg_latency_ms": stats.avg_response_time,
        "p95_latency_ms": stats.get_response_time_percentile(0.95),
        "p99_latency_ms": stats.get_response_time_percentile(0.99),
    }

    print(
        "FINAL_STATS=" + json.dumps(final_stats),
        flush=True,
    )


class CapacityDiffUser(HttpUser):

    wait_time = constant_pacing(1)

    @task
    def calculate(self):

        with self.client.get(
            "/calculate",
            name="/calculate",
            catch_response=True,
            timeout=5,
        ) as response:

            if response.status_code != 200:
                response.failure(
                    f"HTTP status: {response.status_code}"
                )
                return

            try:
                data = response.json()

                if data.get("result") != 5000050000:
                    response.failure("Incorrect calculation result")
                    return

                response.success()

            except ValueError:
                response.failure("Invalid JSON response")
