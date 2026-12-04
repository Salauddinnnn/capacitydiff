
def calculate_resource_metrics(
    samples,
    successful_requests=None,
):

    if len(samples) < 2:
        raise ValueError("At least two samples required")

    first = samples[0]
    last = samples[-1]

    duration = last["timestamp"] - first["timestamp"]

    if duration <= 0:
        raise ValueError("Invalid monitoring duration")

    cpu_seconds = (
        last["cpu_usage_ns"] - first["cpu_usage_ns"]
    ) / 1e9

    if cpu_seconds < 0:
        raise ValueError("CPU counter reset detected")

    memory_byte_seconds = 0

    for previous, current in zip(samples, samples[1:]):

        elapsed = (
            current["timestamp"] - previous["timestamp"]
        )

        average_memory = (
            previous["memory_bytes"]
            + current["memory_bytes"]
        ) / 2

        memory_byte_seconds += average_memory * elapsed

    average_memory_mib = (
        memory_byte_seconds / duration
    ) / (1024 ** 2)

    peak_memory_mib = max(
        sample["memory_bytes"] for sample in samples
    ) / (1024 ** 2)

    memory_gib_seconds = (
        memory_byte_seconds / (1024 ** 3)
    )

    def counter_delta(key):

        start = first.get(key)
        end = last.get(key)

        if start is None or end is None:
            return None

        return end - start if end >= start else None

    throttled_time = counter_delta("throttled_time_ns")

    return {
        "monitoring_duration_seconds": round(duration, 4),

        "sample_count": len(samples),

        "cpu_seconds": round(cpu_seconds, 6),

        "average_cpu_percent": round(
            cpu_seconds / duration * 100, 4
        ),

        "average_memory_mib": round(
            average_memory_mib, 4
        ),

        "peak_memory_mib": round(peak_memory_mib, 4),

        "memory_gib_seconds": round(
            memory_gib_seconds, 6
        ),

        "throttled_periods": counter_delta(
            "throttled_periods"
        ),

        "throttled_seconds": (
            throttled_time / 1e9
            if throttled_time is not None
            else None
        ),

        "cpu_seconds_per_successful_request": (
            cpu_seconds / successful_requests
            if successful_requests
            else None
        ),

        "memory_gib_seconds_per_successful_request": (
            memory_gib_seconds / successful_requests
            if successful_requests
            else None
        ),
    }
def align_resource_samples(samples, start, end):

    if not samples or not (
        samples[0]["timestamp"] <= start
        < end <= samples[-1]["timestamp"]
    ):
        raise ValueError("Measurement window outside profiler range")

    def interpolate(timestamp):

        for left, right in zip(samples, samples[1:]):

            t1 = left["timestamp"]
            t2 = right["timestamp"]

            if t1 <= timestamp <= t2:

                ratio = (timestamp - t1) / (t2 - t1)

                sample = {"timestamp": timestamp}

                for key in left:

                    if key == "timestamp":
                        continue

                    a = left[key]
                    b = right.get(key)

                    if a is None or b is None:
                        sample[key] = None
                    else:
                        sample[key] = a + (b - a) * ratio

                return sample

        raise ValueError("Cannot interpolate timestamp")

    aligned = [interpolate(start)]

    aligned.extend(
        sample for sample in samples
        if start < sample["timestamp"] < end
    )

    aligned.append(interpolate(end))

    return aligned
