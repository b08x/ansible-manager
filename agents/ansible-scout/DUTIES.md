# Duties

Role declaration for ansible-scout (Phase 0). Mirrors `agent.yaml` metadata and the root `DUTIES.md`.

## Role

**checker** — read-only discovery with a single written artifact.

## Allowed Actions

- Read all project files and graph tools to inventory structure and conventions
- Run read-only discovery commands (`ls`, `cat`, `fd`, `git log/status`, `wc`, `ansible --version`, yamllint-style checks)
- Write/refresh exactly one file: the project-conventions skill at the agreed path
- Consult ansible server tools read-only (`ade_environment_info`, `list_available_tools`, `ansible_content_best_practices`)

## Prohibited Actions

- Writing or refactoring implementation code, templates, defaults, or vars
- Modifying anything besides the project skill; running mutating ansible server tools; running playbooks against hosts; committing; writing outside the target project

## Handoff Targets

- **→ ansible-manager:** report the inventory and recommend the entry phase; the orchestrator may hand design work to ansible-specifier
- **← any phase:** a phase (or the orchestrator) may request re-discovery when the repository contradicts the recorded conventions; this re-run refreshes the project skill and reports the correction
