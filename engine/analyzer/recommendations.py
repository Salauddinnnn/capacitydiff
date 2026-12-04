def generate_recommendations(regression_report, cost_report):

    recommendations = []

    performance = regression_report["performance_analysis"]
    metrics = performance["comparisons"]
    capacity = regression_report["capacity_analysis"]

    if metrics["cpu_per_request"]["verdict"] == "FAIL":
        recommendations.append({
            "category": "CPU",
            "priority": "HIGH",
            "issue": "Increased CPU consumption per request",
            "recommendation": (
                "Profile CPU-intensive functions and "
                "review algorithm complexity."
            ),
        })

    if metrics["memory_per_request"]["verdict"] == "FAIL":
        recommendations.append({
            "category": "MEMORY",
            "priority": "HIGH",
            "issue": "Increased memory consumption per request",
            "recommendation": (
                "Inspect memory allocations, object lifecycle "
                "and caching behavior."
            ),
        })

    if metrics["p95_latency_ms"]["verdict"] == "FAIL":
        recommendations.append({
            "category": "LATENCY",
            "priority": "HIGH",
            "issue": "Response latency regression",
            "recommendation": (
                "Profile slow endpoints and investigate "
                "blocking operations and database queries."
            ),
        })

    if capacity["verdict"] == "FAIL":
        recommendations.append({
            "category": "CAPACITY",
            "priority": "CRITICAL",
            "issue": "Reduced application capacity",
            "recommendation": (
                "Investigate resource bottlenecks before "
                "production deployment."
            ),
        })

    if (cost_report.get("additional_replicas") or 0) > 0:
        recommendations.append({
            "category": "COST",
            "priority": "HIGH",
            "issue": "Projected infrastructure cost increase",
            "recommendation": (
                "Optimize resource efficiency before "
                "provisioning additional replicas."
            ),
        })

    return recommendations