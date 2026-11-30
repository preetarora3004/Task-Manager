# DevSecOps Task Manager Capstone

This repository delivers a TypeScript/JavaScript Task Manager with a responsive browser UI, registration/login, SQLite persistence, and a complete local-first DevSecOps delivery platform. It covers Git/Jenkins CI/CD, Docker, Kubernetes/Helm/Minikube, Terraform, Ansible, Prometheus/Grafana, Fluentd/Loki, SonarQube/Trivy, Argo CD GitOps, canary releases, and rollback.

## Architecture

See [architecture](docs/architecture.md). The automated path is: commit -> GitHub Actions -> lint/type/test/audit/Trivy -> immutable Docker image -> GHCR -> Helm canary -> health validation -> promotion or rollback -> metrics and logs.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health/readiness response |
| GET | `/metrics` | Prometheus metrics |
| GET/POST | `/api/tasks` | List/create tasks |
| GET/PUT/DELETE | `/api/tasks/:id` | Read/update/delete a task |

## Local quick start

Prerequisites: Node.js 22+, npm, Docker, Minikube, kubectl, Helm, Terraform, and Ansible. GitHub publishing is optional and requires a GitHub repository and credentials.

```bash
cp .env.example .env
npm ci
npm run lint && npm run typecheck && npm test
npm run build && npm start
curl http://localhost:3000/health
curl -X POST http://localhost:3000/api/tasks -H 'content-type: application/json' -d '{"title":"Demonstrate DevSecOps"}'
```

Open `http://localhost:3000` to register an account and use the responsive Task Manager interface. The default local database is SQLite; Compose and Kubernetes mount persistent storage at `/data`.

For a Docker-only demo: `docker compose up --build`, then open `http://localhost:3000/health`.

## Kubernetes and canary demo

```bash
chmod +x scripts/*.sh
./scripts/demo.sh
# In a second terminal:
curl http://localhost:3000/health
```

`demo.sh` runs quality gates, builds locally into Minikube, installs the Helm chart, waits for stable rollout, and starts a port-forward. For a registry image, run `./scripts/deploy.sh ghcr.io/OWNER/task-manager:SHA`. It installs one canary replica alongside stable replicas, validates its health endpoint, and prints the explicit promotion command. If validation fails, it calls `scripts/rollback.sh`; manual recovery is also `./scripts/rollback.sh`.

## Jenkins CI/CD and GHCR setup

`Jenkinsfile` provides the faculty-required pipeline: checkout, build/test, npm audit/Trivy, optional SonarQube scan, image build/scan, credential-managed registry publish, and GitOps update handoff. Configure a GitHub webhook so Jenkins runs after each push; create Jenkins credentials named `ghcr-credentials` and a SonarQube server named `SonarQube`. GitHub Actions remains an additional CI option. Change `REPLACE_ME` in Helm/Argo CD values before deployment.

For the complete GitHub repository, branches/merge, GitHub Actions, GHCR, SonarQube, and Jenkins webhook procedure, see [GitHub and CI/CD setup](docs/GITHUB_CICD_SETUP.md).

## GitOps

Install Argo CD and apply `gitops/argocd/application.yaml` after replacing the repository URL. Argo CD continuously reconciles the Helm chart from `main`; Jenkins publishes an immutable image and hands off the GitOps image update for a reviewed commit.

## Observability

Install Prometheus/Grafana and import `monitoring/grafana/dashboards/task-manager.json`. The API serves default Node metrics plus `http_requests_total` at `/metrics`. Loki/Promtail is included for local log exploration, while `logging/fluentd/fluent.conf` satisfies the ELK/Fluentd logging option required by the assignment.

## IaC and configuration management

```bash
cd terraform && terraform init && terraform apply -auto-approve
cd ../ansible && ansible-playbook -i inventory.ini playbook.yml
```

Terraform is deliberately runnable without a cloud account and creates only local metadata. Substitute approved cloud modules when cloud account, provider, region, and credential ownership are known. The Ansible playbook is a non-destructive local prerequisite check.

## Security controls

CI runs npm audit, Trivy, and optional SonarQube against the source and built image. Secrets are excluded via `.gitignore`; use GitHub/Kubernetes secrets rather than plaintext. Kubernetes ConfigMap, Secret example, PVC, and least-privilege RBAC resources are supplied. The image and pod run non-root, remove capabilities, set seccomp, and use a read-only filesystem. See [security policy](security/policy.md).

## Submission checklist

- Push this directory to an accessible GitHub repository and make regular, meaningful commits.
- Run the local demo and capture GitHub Actions, pods, Grafana, and Loki screenshots in `docs/screenshots/`.
- Upload the generated capstone report and provide its project/repository link in ZOSIMA.
- Keep cloud credentials, kubeconfig, and Terraform state out of Git.
