#!/usr/bin/env bash
set -euo pipefail
APP_URL="${APP_URL:-http://localhost:8000}"
case "${1:-help}" in
  latency) curl -sX POST "${APP_URL}/chaos/latency_spike?enable=true" | jq . ;;
  errors)  curl -sX POST "${APP_URL}/chaos/error_burst?enable=true" | jq . ;;
  pod-kill)
    POD=$(kubectl get pods -n observability-demo -l app=demo-app -o jsonpath='{.items[0].metadata.name}')
    kubectl delete pod "$POD" -n observability-demo --grace-period=0 --force ;;
  cpu)     curl -sX POST "${APP_URL}/chaos/cpu_burn?enable=true" | jq . ;;
  reset)
    for m in latency_spike error_burst memory_leak cpu_burn; do
      curl -sX POST "${APP_URL}/chaos/${m}?enable=false" > /dev/null
    done; echo "All modes disabled" ;;
  *) echo "Usage: $0 {latency|errors|pod-kill|cpu|reset}" ;;
esac
