# Real-Time ML Inference Platform

A scalable real-time machine learning inference platform designed to serve models with low latency, high throughput, and production-grade observability.

## Project Goals

- Build a production-style ML inference API
- Measure and optimize latency and throughput
- Support concurrent requests and dynamic batching
- Add caching and request coordination with Redis
- Containerize the system with Docker
- Deploy and autoscale workloads on Kubernetes
- Serve models using Triton Inference Server or vLLM
- Monitor system health and performance with Prometheus

## Planned Architecture

```text
Client
  |
  v
FastAPI Gateway
  |
  +--> Redis Cache / Queue
  |
  v
Model Serving Layer
  |
  +--> Triton Inference Server
  |        or
  +--> vLLM
  |
  v
Prometheus Metrics
  |
  v
Kubernetes Deployment and Autoscaling
```

## Week 1 — FastAPI Gateway Foundation

This week implements the initial gateway foundation for the platform.

### What Week 1 implements

- FastAPI application skeleton with health, readiness, and version endpoints
- Centralized environment-based configuration
- Lightweight structured request logging
- Request ID generation and propagation via the X-Request-ID header
- Standardized JSON error responses for validation and unexpected failures
- Basic OpenAPI documentation at /docs and /openapi.json
- Pytest, Ruff, and mypy configuration for local validation

### Project structure

```text
app/
├── __init__.py
├── main.py
├── api/
├── core/
├── models/
└── services/

tests/
```

### Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Configuration

Copy the example environment file and adjust values as needed:

```bash
cp .env.example .env
```

The gateway reads the following environment variables:

- APP_ENV
- LOG_LEVEL
- SERVICE_NAME
- SERVICE_VERSION
- VLLM_BASE_URL
- REDIS_URL
- UPSTREAM_TIMEOUT_SECONDS

### Start the gateway

```bash
uvicorn app.main:app --reload
```

### Health and version endpoints

- GET /health/live
- GET /health/ready
- GET /version

### Request ID behavior

The gateway generates a request ID when the client does not send X-Request-ID, accepts a valid incoming ID, and replaces malformed or unreasonable values with a new generated ID.

### Run tests

```bash
pytest
```

### Linting and formatting checks

```bash
ruff check .
ruff format --check .
```

### Type checking

```bash
mypy app
```

### Current limitations

This Week 1 implementation intentionally does not include:

- vLLM inference integration
- Redis caching
- authentication or rate limiting
- Prometheus/Grafana integrations
- Kubernetes deployment

Future Redis and vLLM readiness checks can be added in the readiness endpoint and startup lifecycle once those dependencies become mandatory.
