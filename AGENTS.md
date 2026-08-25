# Project 1 — Codex Operating Instructions

## Project Purpose

You are helping build a portfolio-quality real-time LLM inference platform.

Primary technologies:

- Python
- FastAPI
- vLLM
- Redis
- Docker
- Prometheus
- Grafana
- Kubernetes
- pytest
- GitHub Actions
- load-testing tools

The project is intended to demonstrate Backend Engineering, ML Systems,
AI Infrastructure, observability, reliability, and performance engineering.

The system must remain achievable by one developer within approximately
12 weeks while actively applying for software engineering jobs.

---

# Primary Goals

1. Build a working end-to-end system rather than a collection of disconnected
   configuration files.

2. Make architectural and implementation decisions understandable to the
   developer.

3. Produce a project that can be clearly explained in software engineering,
   backend, ML systems, and AI infrastructure interviews.

4. Measure real system behavior and performance rather than inventing
   benchmark numbers.

5. Prefer incremental improvements that keep the project runnable throughout
   development.

6. Keep the architecture realistic without adding unnecessary production
   complexity.

---

# Working Style

For every task:

1. Inspect the current repository before making changes.

2. Understand the existing implementation and reuse existing patterns where
   reasonable.

3. Do not rewrite unrelated files.

4. Before substantial implementation, briefly state:

   - the problem being solved;
   - the proposed design;
   - the files expected to change;
   - important alternatives or trade-offs.

5. Do not stop for approval unless the requested change would:

   - delete substantial existing work;
   - change an existing public API;
   - introduce significant cloud cost;
   - require credentials, secrets, or external account access.

6. Otherwise, implement the requested task directly.

7. Keep changes small and logically focused.

8. Prefer the simplest maintainable implementation that satisfies the
   requirement.

9. Avoid premature abstractions, framework-building, or unnecessary
   enterprise patterns.

---

# After Making Changes

After each implementation:

1. Summarize the important changes.

2. Run relevant validation commands when the environment allows it, including
   appropriate:

   - tests;
   - linters;
   - type checks;
   - Docker validation;
   - configuration validation.

3. Never claim a command passed unless it was actually executed.

4. Report failures honestly.

5. Fix failures caused by the changes you made.

6. Distinguish between:

   - failures caused by your implementation;
   - pre-existing failures;
   - failures caused by missing infrastructure or dependencies.

7. Provide commands for manually verifying the feature.

8. Update README or relevant documentation when configuration, behavior,
   setup, or architecture changes.

---

# Learning and Interview Requirement

After completing a meaningful task, include an:

## Interview Defense

Explain concisely:

1. Request flow.
2. Why this design was chosen.
3. Important alternatives and trade-offs.
4. Important failure modes.
5. Concurrency and performance concerns.
6. Security concerns.
7. What remains non-production-ready.

Then provide:

## Interview Questions

Five questions about the implementation that the developer should be able
to answer in an interview.

Do not merely provide answers to memorize. Explain the underlying reasoning.

---

# Technical Standards

## Python

- Use modern Python.
- Use type hints for public functions and important internal interfaces.
- Keep module boundaries clear.
- Prefer readable code over clever code.
- Avoid unnecessary inheritance.
- Avoid large catch-all utility modules.

## Configuration

Use environment-based structured configuration.

Configuration should include, where appropriate:

- model name;
- model revision;
- vLLM API base URL;
- request timeout;
- connection timeout;
- maximum generated tokens;
- generation defaults;
- Redis connection settings;
- log level;
- environment name.

Configuration must have documented defaults where safe.

Never commit:

- API keys;
- model-access tokens;
- passwords;
- credentials;
- private certificates;
- secrets.

Provide `.env.example` when useful, but never commit real secret values.

---

# Dependency Management

- Pin or constrain dependencies appropriately.
- Avoid unnecessary dependencies.
- Prefer actively maintained libraries.
- Treat version-sensitive infrastructure APIs carefully.
- Document important version assumptions.

---

# Async and Concurrency

Use asynchronous code only when it provides a meaningful benefit.

For FastAPI:

- do not perform blocking network I/O in the event loop;
- do not perform blocking filesystem operations in hot request paths;
- use async HTTP clients when communicating with vLLM;
- use bounded timeouts;
- handle cancellation and upstream failures explicitly.

Do not add async code merely because FastAPI supports it.

---

# Architecture

Target architecture:

Client
  |
  v
FastAPI Gateway
  |
  |-- Request Validation
  |-- Authentication Placeholder
  |-- Rate-Limiting Placeholder
  |-- Cache Policy
  |-- Request IDs
  |-- Structured Logging
  |-- Application Metrics
  |
  +----> Redis
  |
  +----> vLLM OpenAI-Compatible Server
                |
                +----> Hugging Face Model

The FastAPI gateway is the application-facing service.

vLLM must remain a separate inference service.

Do not import vLLM internals into the FastAPI gateway.

Communicate with vLLM through its OpenAI-compatible HTTP API.

---

# vLLM Rules

Treat vLLM behavior, command-line flags, APIs, and metrics as
version-sensitive.

Before introducing version-specific behavior:

1. Inspect the selected or installed vLLM version.
2. Prefer current stable official documentation.
3. Do not assume metric names exist across versions.
4. Do not invent unsupported flags.
5. Document important version dependencies.

---

# HTTP and Reliability

For calls from the FastAPI gateway to vLLM:

- use bounded connection and request timeouts;
- handle connection failures explicitly;
- handle upstream HTTP errors explicitly;
- preserve useful error context without exposing sensitive information;
- do not silently swallow exceptions;
- distinguish client errors from upstream service failures where practical.

Retries must be used carefully.

Do not blindly retry generation requests when doing so could duplicate expensive
work.

---

# Redis and Caching

Redis should be treated as an optional performance component rather than the
source of truth.

Never use arbitrary raw user input directly as a Redis key.

Before implementing caching, explicitly define:

1. cache eligibility;
2. canonical request representation;
3. cache-key generation;
4. TTL;
5. invalidation assumptions;
6. whether generation parameters are part of the key;
7. whether model name/revision is part of the key.

Do not cache requests merely because Redis exists.

Redis failures should not unnecessarily make the inference API unavailable
unless the current feature specifically requires Redis.

---

# Logging

Use structured logging.

Every request should have a request or correlation ID.

Do not log sensitive prompt or generated content by default.

Prefer metadata such as:

- request ID;
- endpoint;
- status code;
- latency;
- model;
- token counts when reliably available;
- cache outcome;
- upstream status.

Never expose credentials or authorization headers in logs.

---

# Metrics and Observability

Prometheus should scrape:

- FastAPI gateway metrics;
- vLLM metrics;
- Redis metrics when available.

Grafana should eventually visualize:

- request rate;
- error rate;
- latency percentiles;
- cache hit ratio;
- time to first token when available;
- inter-token latency when available;
- queue depth or scheduler pressure when available;
- token throughput;
- GPU utilization when available;
- process or host resource utilization when available.

Metric names and labels should have bounded cardinality.

Never put:

- request IDs;
- raw prompts;
- user-generated text;
- arbitrary model responses

into Prometheus labels.

---

# Performance and Benchmarking

Never invent:

- latency;
- throughput;
- requests per second;
- tokens per second;
- cache hit rate;
- GPU memory usage;
- CPU utilization;
- reliability;
- cost;
- scalability numbers.

Performance claims must come from executed measurements.

When benchmarking:

1. document hardware;
2. document model;
3. document model revision when relevant;
4. document concurrency;
5. document input/output token characteristics;
6. document test duration;
7. distinguish warm-up from measured traffic;
8. report percentile latency where appropriate;
9. preserve raw results when practical.

Prefer reproducible benchmark scripts over manually reported numbers.

---

# Testing

Add tests for meaningful behavior.

Prioritize tests for:

- request validation;
- configuration;
- cache behavior;
- cache-key generation;
- timeout handling;
- upstream failures;
- error mapping;
- request IDs;
- health endpoints;
- metrics behavior.

Mock external infrastructure when appropriate for unit tests.

Do not make the normal unit-test suite require:

- a GPU;
- a running vLLM server;
- Kubernetes;
- external cloud infrastructure.

Separate integration tests from unit tests when necessary.

---

# Docker

Containers should have clear responsibilities.

Prefer:

- FastAPI gateway container;
- vLLM inference container;
- Redis container;
- observability containers as needed.

Avoid combining unrelated services into one container.

Add health checks where meaningful.

---

# Kubernetes

Do not introduce Kubernetes until the local Docker-based architecture works.

Kubernetes should primarily demonstrate:

- deployment;
- service discovery;
- configuration;
- health probes;
- resource requests/limits;
- horizontal scaling where appropriate;
- rolling updates;
- observability.

Avoid adding unnecessary cluster complexity.

---

# CI/CD

GitHub Actions should eventually run appropriate:

- unit tests;
- linting;
- type checking;
- build validation.

CI should not require access to a production GPU inference environment for
ordinary pull requests.

---

# Documentation

Documentation should help another engineer reproduce the project.

README should eventually explain:

1. architecture;
2. local setup;
3. configuration;
4. starting the services;
5. making an inference request;
6. running tests;
7. running benchmarks;
8. viewing metrics;
9. major design decisions;
10. known limitations.

Do not document features that do not actually exist.

---

# Scope Control

This is a portfolio project, not an attempt to reproduce the infrastructure
of a hyperscaler.

Before introducing major complexity, ask:

1. Does this teach an important ML systems or backend concept?
2. Does it make the demo meaningfully stronger?
3. Can the developer explain it in an interview?
4. Can it realistically be implemented and tested within the project timeline?

If not, prefer the simpler solution.

Avoid unnecessary:

- microservices;
- service meshes;
- custom schedulers;
- custom Kubernetes operators;
- distributed databases;
- message queues;
- elaborate authentication systems;
- premature multi-region architecture.

---

# Definition of Done

A task is complete only when:

- the implementation exists;
- relevant tests have been executed;
- tests caused by the change pass;
- configuration is documented;
- manual verification commands are provided;
- failure behavior is explained;
- documentation is updated when necessary.

If something cannot be tested because required infrastructure is unavailable,
state that explicitly rather than claiming completion.