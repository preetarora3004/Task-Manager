#!/usr/bin/env bash
set -euo pipefail
IMAGE="${1:?Usage: ./scripts/deploy.sh ghcr.io/owner/task-manager:tag}"
NAMESPACE="${NAMESPACE:-task-manager}"
REPOSITORY="${IMAGE%:*}"; TAG="${IMAGE##*:}"
kubectl apply -f kubernetes/namespace.yaml
helm upgrade --install task-manager helm/task-manager --namespace "$NAMESPACE" --create-namespace --set image.repository="$REPOSITORY" --set image.tag="$TAG" --set canary.enabled=true --set canary.imageTag="$TAG"
kubectl apply -f kubernetes/pdb-hpa.yaml -n "$NAMESPACE"
kubectl rollout status deployment/task-manager -n "$NAMESPACE" --timeout=120s
kubectl rollout status deployment/task-manager-canary -n "$NAMESPACE" --timeout=120s
CANARY_POD=$(kubectl get pod -n "$NAMESPACE" -l app=task-manager,track=canary -o jsonpath='{.items[0].metadata.name}')
kubectl exec -n "$NAMESPACE" "$CANARY_POD" -- node -e "fetch('http://127.0.0.1:3000/health').then(r=>process.exit(r.ok?0:1))" || { ./scripts/rollback.sh; exit 1; }
echo "Canary passed. Promote with: helm upgrade task-manager helm/task-manager -n $NAMESPACE --set image.repository=$REPOSITORY --set image.tag=$TAG --set canary.enabled=false"
