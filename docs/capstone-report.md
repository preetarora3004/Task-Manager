# DevSecOps Task Manager Capstone Report

## Problem and objective

The project demonstrates a reproducible DevSecOps delivery platform for a Node.js, Express, and TypeScript Task Manager API. The objective is to automate and document the lifecycle from a Git commit through quality/security checks, a container image, Kubernetes delivery, observability, and safe rollback.

## Architecture and design

`Developer -> GitHub Actions -> lint/type/test/npm audit/Trivy -> Docker/GHCR -> Helm canary -> health validation -> promotion or rollback -> Prometheus/Grafana/Loki`.

The API is stateless and exposes health and Prometheus metrics. Helm deploys stable and canary workloads; Kubernetes probes, HPA, a PDB, resource limits, non-root security context, and a default-deny NetworkPolicy form the workload baseline. Terraform is provider-neutral and runnable locally; Ansible checks workstation prerequisites without changing the host.

## Implementation evidence

The repository includes a TypeScript API, responsive browser UI, registration/login, SQLite persistence, and Supertest tests; Dockerfile and Compose configuration; Jenkinsfile and GitHub Actions; Helm templates for stable/canary deployments; Kubernetes ConfigMap, Secret example, PVC, RBAC, PDB/HPA, and NetworkPolicy; Terraform module; Ansible deployment playbook; Prometheus alerts/Grafana dashboard; Fluentd and Loki logging configuration; SonarQube/Trivy policy; Argo CD GitOps application; and deploy/rollback/demo scripts. Structured sample logs are at `sample-data/demo.log`.

## Testing results

On 29 November 2026, the local workstation successfully ran `npm run lint`, `npm run typecheck`, `npm test` (4 of 4 tests passed), and `npm run build`. Tested API behaviors were health response, task lifecycle, bad-input/not-found handling, and metrics endpoint response.

Docker build was attempted but could not run because the local Docker daemon socket was unavailable. Minikube, Helm, Terraform, Ansible, GitHub Actions, GHCR publish, Prometheus/Grafana/Loki, canary promotion, and rollback were not executed in this environment. They are supplied as reproducible, documented configurations and require their local tools, an active Docker daemon/cluster, and (for GHCR/CI deployment) GitHub repository credentials and optional `KUBECONFIG_B64` secret.

## Demo instructions

1. Install Node.js 22+, Docker, Minikube, kubectl, Helm, Terraform, and Ansible.
2. Run `npm ci && npm run lint && npm run typecheck && npm test`.
3. Run `docker compose up --build` and call `/health`.
4. Run `./scripts/demo.sh` for a Minikube deployment and port-forward.
5. Use `./scripts/deploy.sh ghcr.io/OWNER/task-manager:TAG` for a canary deployment. Promote only after validation; use `./scripts/rollback.sh` on failure.
6. Push to an accessible GitHub repository to trigger CI; configure GitHub and cluster secrets only in the repository settings.

## Security and recoverability

CI enforces npm audit and Trivy filesystem/image checks. The runtime image is non-root with a read-only root filesystem; Kubernetes removes capabilities and enables RuntimeDefault seccomp. No secrets are committed. Immutable SHA tags, Helm history, health probes, canary validation, and the rollback script give traceability and recovery.

## Conclusion and future scope

The artifact provides an end-to-end implementation designed for local-first repeatability and later cloud adoption. The next validation evidence to capture is a successful Docker build, Minikube rollout, Grafana metric view, Loki query, CI workflow run, and an intentional canary rollback. Cloud Terraform modules can be added only after provider/account requirements are approved.
