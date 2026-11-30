# Architecture

```mermaid
flowchart LR
  Dev[Developer commit] --> GH[GitHub Actions]
  GH --> Q[Lint Typecheck Tests npm audit Trivy]
  Q --> IMG[Docker image GHCR]
  IMG --> C[Canary deployment]
  C --> V[Health and smoke validation]
  V -->|pass| P[Promote stable]
  V -->|fail| R[Helm rollback]
  P --> O[Prometheus Grafana Loki]
```

The API is a stateless Express service. Kubernetes provides replicas, probes, resource constraints, a PodDisruptionBudget, HPA, and a default-deny NetworkPolicy baseline. Helm represents stable and canary Deployments. Prometheus pulls `/metrics`; structured Node logs are collected by Promtail and queried through Loki/Grafana.

The repository intentionally uses a local Terraform resource so its IaC workflow can be executed without a paid cloud account. Terraform is the extension point for cloud networking, Kubernetes, IAM, and registry policies after a provider is approved.
