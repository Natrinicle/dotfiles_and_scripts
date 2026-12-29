---
paths:
  - "**/Chart.yaml"
  - "**/values*.yaml"
  - "**/templates/**"
  - "**/helm-charts/**"
---

# Helm & Kubernetes Rules

- Run `yamllint -d relaxed` on all YAML files after modification
- Run `hadolint` on Dockerfiles
- Never hardcode image tags as `latest` — always use specific versions
- Validate Helm templates render correctly: `helm template . --debug`
- Check for security contexts in pod specs (runAsNonRoot, readOnlyRootFilesystem)
- Use `kube-linter lint` on rendered manifests when available
- For values.yaml: document all configurable values with comments
