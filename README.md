# CapacityDiff

### Pre-deployment Infrastructure Intelligence Platform

CapacityDiff is a local-first infrastructure analysis
platform that detects performance regressions and
estimates the infrastructure cost impact of code
changes before production deployment.

## Problem Statement

A code change can pass functional tests while increasing
CPU consumption, response latency and infrastructure costs.

CapacityDiff compares two application versions under
controlled benchmark conditions to identify these risks
before deployment.

## Core Features

- GitHub repository and commit comparison
- Automated Docker image builds
- Isolated benchmark containers with resource limits
- Locust-based load testing
- CPU and memory profiling
- Adaptive capacity estimation
- Performance regression detection
- Infrastructure cost projections
- Traffic growth simulation from 1x to 10x
- Resource right-sizing and eligibility analysis
- Rule-based regression investigation
- Automated resource cleanup
- React analytics dashboard
- GitHub Actions CI/CD integration
- Prometheus and Grafana monitoring
- Kubernetes demo deployment and scaling

## Architecture

```mermaid
flowchart TD
    A[React Dashboard] --> B[FastAPI Backend]
    B --> C[(PostgreSQL)]
    B --> D[Analysis Orchestrator]
    G[GitHub Actions] --> D
    D --> E[Git Repository Manager]
    E --> F[Docker Runtime]
    F --> H[Baseline Container]
    F --> I[Candidate Container]
    H --> J[Locust Load Testing]
    I --> J
    H --> K[Resource Profiler]
    I --> K
    J --> L[Analysis Engine]
    K --> L
    L --> M[Regression Detection]
    L --> N[Capacity Estimation]
    L --> O[Cost and Traffic Simulation]
    L --> P[Resource Optimization]
    L --> Q[Regression Investigation]
    M --> R[Impact Report]
    N --> R
    O --> R
    P --> R
    Q --> R
    R --> C
    B --> S[Prometheus]
    S --> T[Grafana]
```

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite, Recharts |
| Backend | Python, FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy, Alembic |
| Runtime | Docker, Docker Compose |
| Benchmarking | Locust, Docker SDK |
| CI/CD | GitHub Actions |
| Monitoring | Prometheus, Grafana |
| Orchestration Demo | Kubernetes, Minikube |
| Testing | Pytest |

## Actual Integration Test Results

Analysis ID: 15

Benchmark endpoint: /calculate

Both application versions were tested with a 1 vCPU
and 256 MiB memory limit, using three fixed-load
benchmark repetitions.

| Metric | Baseline | Candidate | Change |
|---|---:|---:|---:|
| P95 latency | 61 ms | 260 ms | +326.23% |
| CPU time per successful request | 2.508 ms | 11.604 ms | +362.74% |
| Estimated capacity | 79.54 RPS | 10.56 RPS | -86.72% |
| Memory-time per request | 1.4837 MiB-s | 1.4615 MiB-s | -1.49% |

Analysis verdict: FAIL

The candidate contained an intentionally inefficient
implementation. CapacityDiff detected increased CPU
consumption, latency and reduced estimated capacity.

## Infrastructure Cost Projection

Assumptions:

- Expected traffic: 1,000 requests per second
- Hourly replica cost: $0.05
- Target utilization: 70%
- Monthly operating hours: 730
- Linear replica scaling

| Metric | Baseline | Candidate |
|---|---:|---:|
| Required replicas | 18 | 136 |
| Monthly projected cost | $657 | $4,964 |

Projected additional monthly cost: $4,307

Projected additional annual cost: $51,684

These are model-based projections from local benchmark
measurements, not actual cloud bills or verified savings.

## Traffic Growth Simulation

| Traffic | Baseline replicas | Candidate replicas |
|---|---:|---:|
| 1,000 RPS | 18 | 136 |
| 2,000 RPS | 36 | 271 |
| 3,000 RPS | 54 | 407 |
| 5,000 RPS | 90 | 677 |
| 10,000 RPS | 180 | 1354 |

## Local Startup

Prerequisites:

- Linux or WSL Ubuntu
- Python 3.14
- Node.js 22
- Docker and Docker Compose
- Git
- Configured environment variables
- Installed Python and frontend dependencies
- Initialized PostgreSQL database and migrations
- Built CapacityDiff load-testing image

The following scripts start an existing configured
installation.

Terminal 1 - Backend:

```bash
./scripts/start-backend.sh
```

Terminal 2 - Infrastructure (start this first):

```bash
./scripts/start-infra.sh
```

Terminal 3 - Frontend:

```bash
./scripts/start-frontend.sh
```

## Service Endpoints

| Service | URL |
|---|---|
| Dashboard | http://127.0.0.1:5173 |
| Backend API | http://127.0.0.1:8000 |
| API Documentation | http://127.0.0.1:8000/docs |
| Prometheus | http://127.0.0.1:9090 |
| Grafana | http://127.0.0.1:3000 |

## Testing

```bash
python -m pytest tests/ -q
```

Frontend build:

```bash
cd frontend
npm run build
```

## Project Structure

```text
capacitydiff/
├── backend/
├── frontend/
├── engine/
├── cli/
├── demo/
├── ci-demo/
├── infra/
│   ├── monitoring/
│   └── kubernetes/
├── benchmarks/
├── tests/
├── scripts/
├── docs/
└── .github/workflows/
```

## Current Limitations

- Designed for trusted repositories in a local environment.
- Docker resource restrictions are not a complete
  security sandbox for untrusted code.
- Cost projections use user-provided pricing.
- Capacity measurements are preliminary estimates.
- Generic HTTP benchmarks validate response status,
  not complete business transaction correctness.
- Regression investigation provides hypotheses,
  not confirmed root causes.
- Successful capacity-based right-sizing recommendation
  still requires end-to-end verification.
- The final integration test correctly rejected all
  tested resource profiles.
- Latency investigation correction requires verification.
- Kubernetes deployment covers the demo application,
  not the entire platform.
- Public production deployment requires additional
  authentication, isolation and security hardening.

## Future Improvements

- Live cloud pricing integration
- Distributed benchmark workers
- Stronger workload isolation
- Business transaction validation
- Function-level performance profiling
- Repeated capacity boundary validation
- Production authentication and authorization

## Author

Salauddin Gour

BCA Graduate | DevOps and Cloud Engineering

Built as a practical engineering project focused on
infrastructure efficiency, automation, observability
and pre-deployment performance analysis.
