#!/usr/bin/env bash
set -euo pipefail
npm ci; npm run lint; npm run typecheck; npm test
docker build -t task-manager:local .
minikube start
minikube image build -t task-manager:local .
helm upgrade --install task-manager helm/task-manager -n task-manager --create-namespace --set image.repository=task-manager --set image.tag=local --set image.pullPolicy=Never
kubectl rollout status deployment/task-manager -n task-manager
kubectl port-forward svc/task-manager 3000:80 -n task-manager
