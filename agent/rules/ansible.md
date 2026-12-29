---
paths:
  - "**/ansible*/**"
  - "**/playbook*/**"
  - "**/roles/**"
  - "**/inventory/**"
  - "**/group_vars/**"
  - "**/host_vars/**"
---

# Ansible Rules

## Task Structure
- Every task MUST have a descriptive `name:` — unnamed tasks are lint failures
- Use `become: true` explicitly on tasks that need privilege escalation — never rely on play-level `become`
- Always use `ansible.builtin.` FQCN prefix for built-in modules (e.g., `ansible.builtin.copy`, not `copy`)

## Module Selection
- Use specific modules instead of `shell:` or `command:` when one exists (e.g., `ansible.builtin.apt` not `shell: apt-get install`)
- If `shell:` or `command:` is genuinely needed, add `changed_when:` to avoid false "changed" reports
- Use `ansible.builtin.template` over `ansible.builtin.copy` when content has variables

## Variables & Conditionals
- Quote variables in `when:` clauses: `when: my_var is defined` not `when: "{{ my_var }}"` (no Jinja in when)
- Use `| default()` filter for optional variables to prevent undefined errors
- Put sensitive variables in vault-encrypted files, never in plain group_vars

## Role Structure
- Follow standard layout: `tasks/`, `handlers/`, `templates/`, `files/`, `vars/`, `defaults/`, `meta/`
- `defaults/main.yml` for overridable defaults, `vars/main.yml` for internal constants
- Always define role dependencies in `meta/main.yml`

## Idempotency
- Tasks must be idempotent — running twice should produce no changes on second run
- Use `creates:` or `removes:` arguments with shell/command to skip when already done
- Test with `--check --diff` mode

## Linting
- `ansible-lint` runs automatically via PostToolUse hook on Ansible files
- Run `ansible-playbook --syntax-check` before committing new playbooks
