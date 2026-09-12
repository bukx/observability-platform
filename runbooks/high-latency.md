# Runbook: High P99 Latency on /orders

**Alerts:** HighP99Latency, HighErrorRate, DemoAppDown

## 1. Acknowledge (< 2 min)
- [ ] Open Grafana SLI Dashboard
- [ ] Confirm whether the incident is local Docker Compose or Kubernetes-based

## 2. Diagnose (< 10 min)
- Check traces in Jaeger for `service=demo-app`, operation `POST /orders`
- Check Prometheus for latency, request rate, and `up{job="demo-app"}`
- Check if chaos injection is active:
  `curl -X POST "http://localhost:8000/chaos/latency_spike?enable=false"`
- In Kubernetes, confirm pods are healthy:
  `kubectl get pods -n observability-demo -l app=demo-app`

## 3. Mitigate
- If chaos is enabled, reset it:
  `./chaos-scripts/chaos-runner.sh reset`
- If local services are unhealthy, restart the stack:
  `docker compose restart demo-app otel-collector prometheus`
- If Kubernetes pods are overloaded, scale the deployment:
  `kubectl scale deployment demo-app -n observability-demo --replicas=6`

## 4. Verify
- [ ] P99 < 1.5s on Grafana
- [ ] No new alerts
- [ ] `/health` and `/metrics` both respond
- [ ] Scale back replicas if needed

## 5. Post-Incident
- [ ] Write postmortem
- [ ] Update this runbook
