# Project 2: Full-Stack Observability & Incident Response Platform

## Tools: Kubernetes, Docker, OpenTelemetry, Prometheus, Grafana, ELK Stack, PagerDuty, Python, Bash

## Quick Start
```bash
kubectl apply -f k8s/app/            # Deploy instrumented app
kubectl apply -f k8s/prometheus/      # Prometheus + Alertmanager
kubectl apply -f k8s/grafana/         # Dashboards
kubectl apply -f k8s/elk/            # ELK logging stack
kubectl apply -f k8s/otel-collector/ # Trace collection

# Inject chaos and observe:
./chaos-scripts/chaos-runner.sh latency
./chaos-scripts/chaos-runner.sh errors
./chaos-scripts/chaos-runner.sh reset
```

## Success Metrics
- MTTR: <30 min with structured runbooks
- Alert detection: <3 min from fault to page
- Three-pillar coverage: metrics + traces + logs correlated
