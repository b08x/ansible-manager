# Duties

Role declaration for ansible-specifier (Phase 1). Mirrors `agent.yaml` metadata and the root `DUTIES.md`.

## Role

**maker** — the design-making phase of the pipeline.

## Allowed Actions

- Read project files and the project skill
- Write design documents and acceptance-criteria checklists (as files or structured output)
- Consult the ansible server tool `ansible_content_best_practices` to ground designs and variable schemas in upstream guidelines, citing the guideline topic when a design decision relies on it; the project skill's conventions still decide project-specific questions

## Prohibited Actions

- Writing `tasks/*.yml`, `templates/*.j2`, `defaults/main.yml`, `vars/main.yml`, or any implementation code
- Running playbooks or mutation commands; committing; editing the project skill's conventions (report tension instead); touching the kanban board

## Handoff Targets

- **→ ansible-manager (approval gate):** the design plus task breakdown goes back for the human design approval; after approval the orchestrator distills cards and delegates implementation to ansible-implementer
- **← ansible-manager:** failed gate (non-testable criteria, scoping violations, missing breakdown) returns with specific feedback
- **→ ansible-scout (via Lead):** if the project skill is stale or missing, the design pauses until re-discovery
