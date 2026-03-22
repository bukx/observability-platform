# Runbook: High P99 Latency on /orders

**Alert:** HighP99Latency (>2s) / CriticalP99Latency (>5s)

## 1. Acknowledge (< 2 min)
- [ ] Ack PagerDuty alert
- [ ] Open Grafana SLI Dashboard
- [ ] Check: recent deployment? (ArgoCD sync history)

## 2. Diagnose (< 10 min)
- Check traces: Jaeger → service=demo-app, operation=POST /orders, minDuration=2s
- Check resources: `kubectl top pods -n observability-demo -l app=demo-app`
- Check DB latency in Prometheus
- Check if chaos injection active: `curl http://demo-app:8000/chaos/latency_spike`

## 3. Mitigate
- If downstream slow: `kubectl scale deployment demo-app --replicas=6`
- If chaos active: `./chaos-scripts/chaos-runner.sh reset`
- If bad deploy: `argocd app rollback demo-app`

## 4. Verify
- [ ] P99 < 1.5s on Grafana
- [ ] No new alerts
- [ ] Scale back replicas if needed

## 5. Post-Incident
- [ ] Write postmortem
- [ ] Update this runbook
