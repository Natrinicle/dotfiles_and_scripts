---
paths:
  - "**/*.tf"
  - "**/*.tfvars"
  - "**/terraform-*/**"
  - "**/tf-*/**"
  - "**/tofu-*/**"
---

# IaC Plan Analysis

## Structured Plan Review
When analyzing `tofu plan` or `terraform plan` output:

1. **Always prefer JSON format**: Ask the user to run `tofu plan -out=tfplan && tofu show -json tfplan` for structured analysis rather than parsing raw text output
2. **Categorize changes** by risk level:
   - **Critical**: destroy, replace (forces new), security group changes, IAM changes, encryption changes
   - **High**: modify in-place on production resources, network changes, DNS changes
   - **Medium**: tag changes, scaling changes, non-critical config updates
   - **Low**: output changes, local-only changes, comment-only changes

## What to Check
- Resources being destroyed or replaced — always flag these prominently
- Security group rule changes — verify no `0.0.0.0/0` ingress on sensitive ports
- IAM policy changes — verify principle of least privilege
- State drift — compare plan against expected state
- Dependency chains — will destroying X cascade to Y?
- Count/for_each index changes — can cause unexpected destroy+recreate

## Reporting Format
When presenting plan analysis to the user:
```
## Plan Summary
- X to add, Y to change, Z to destroy

## Critical Changes (requires review)
- [resource] — [what's changing and why it's critical]

## Recommendations
- [any suggestions for safer alternatives]
```
