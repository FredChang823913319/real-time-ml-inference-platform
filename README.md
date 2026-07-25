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
