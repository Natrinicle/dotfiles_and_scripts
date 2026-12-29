---
paths:
  - "**/docker-compose*.yaml"
  - "**/docker-compose*.yml"
  - "**/*.xml"
  - "**/config.d/**"
  - "**/conf.d/**"
---

# Configuration Directory Conventions

## Drop-in `.d` Directories
When a service supports drop-in configuration directories (e.g., `config.d/`, `conf.d/`),
always place custom configuration fragments there rather than modifying the main config file.

### Exceptions
Some services have file types that use a **different root element** than the main config
and cannot be placed in the auto-merge `.d` directory. Examples:

- **ClickHouse UDF definitions** use `<functions>` root, not `<clickhouse>`.
  They must be placed at `/etc/clickhouse-server/` (not `config.d/`) and loaded
  via the `user_defined_executable_functions_config` glob setting.
  Document this exception with an inline comment in the compose file.

### General Rules
- Mount custom configs to `.d/` directories when the service supports it
- If a file cannot go in `.d/`, add a comment explaining why
- Prefer separate files per concern over monolithic config files
- Use `:ro` (read-only) mounts for config files
