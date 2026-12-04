
import time
import threading
import docker


class DockerProfiler:

    def __init__(self, container_name, interval=1.0):
        self.client = docker.from_env()
        self.container = self.client.containers.get(
            container_name
        )

        self.interval = interval
        self.samples = []
        self.error = None

        self._stop_event = threading.Event()
        self._thread = None

    def collect_sample(self):

        stats = self.container.stats(
            stream=False,
            one_shot=True,
        )

        cpu = stats["cpu_stats"]
        memory = stats["memory_stats"]

        throttling = cpu.get("throttling_data", {})

        return {
            "timestamp": time.monotonic(),

            "cpu_usage_ns": cpu[
                "cpu_usage"
            ]["total_usage"],

            "memory_bytes": memory["usage"],

            "memory_limit_bytes": memory["limit"],

            "throttled_periods": throttling.get(
                "throttled_periods"
            ),

            "throttled_time_ns": throttling.get(
                "throttled_time"
            ),
        }

    def _monitor(self):

        try:
            while not self._stop_event.wait(self.interval):
                self.samples.append(
                    self.collect_sample()
                )

        except Exception as exc:
            self.error = exc
            self._stop_event.set()

    def start(self):

        if self._thread is not None:
            raise RuntimeError("Profiler already started")

        self.samples = [self.collect_sample()]
        self.error = None
        self._stop_event.clear()

        self._thread = threading.Thread(
            target=self._monitor,
            daemon=True,
        )

        self._thread.start()

    def stop(self):

        if self._thread is None:
            raise RuntimeError("Profiler not started")

        self._stop_event.set()
        self._thread.join()
        self._thread = None

        if self.error:
            raise RuntimeError(
                "Resource monitoring failed"
            ) from self.error

        self.samples.append(
            self.collect_sample()
        )

        return self.samples
