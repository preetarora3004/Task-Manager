#!/usr/bin/env bash
set -euo pipefail
NAMESPACE="${NAMESPACE:-task-manager}"
helm rollback task-manager -n "$NAMESPACE"
kubectl rollout status deployment/task-manager -n "$NAMESPACE" --timeout=120s
kubectl delete deployment task-manager-canary -n "$NAMESPACE" --ignore-not-found
echo "Rollback completed."
