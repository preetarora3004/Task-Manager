# Security policy

No secrets are committed. Use GitHub Actions secrets for `KUBECONFIG_B64` and Kubernetes Secrets for runtime values. CI blocks high and critical fixable package, filesystem, and image vulnerabilities. The container runs as a non-root user with a read-only root filesystem; Kubernetes drops Linux capabilities and uses the RuntimeDefault seccomp profile. Review `npm audit` and Trivy reports before promotion.
