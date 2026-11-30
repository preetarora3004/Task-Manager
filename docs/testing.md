# Testing and evidence

| Check | Command | Evidence |
|---|---|---|
| Lint | `npm run lint` | CI gate; no lint errors required |
| Type check | `npm run typecheck` | CI gate; strict TypeScript compile |
| API tests | `npm test` | Jest/Supertest create, read, update, delete, validation, metrics |
| Dependency scan | `npm audit --audit-level=high` | CI fails on high/critical audit findings |
| Filesystem/image scan | Trivy actions | CI fails on high/critical fixable findings |
| Container | `docker build -t task-manager:local .` | non-root health-checked image |
| Kubernetes | `./scripts/demo.sh` | rollout and local API port-forward |
| Canary and rollback | `./scripts/deploy.sh IMAGE`, `./scripts/rollback.sh` | health-gated canary, Helm revision restore |

The report labels local results separately from cloud-only steps. Add screenshots from a successful GitHub Actions run, `kubectl get pods`, Grafana, and Grafana Explore to `docs/screenshots/` before faculty submission.
