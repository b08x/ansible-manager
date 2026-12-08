# Migration Guide: v1.0 (15 patterns) → v2.0 (7 essential patterns)

Historical record. v1.0 derived 15 patterns from a specific codebase, which created circular references and included anti-patterns. v2.0 keeps 7 essential patterns aligned with ist-gray-iac-ansible (verified December 2026). This file is historical/migration documentation — active guidance lives in `patterns.md`.

## What Was Removed (and Why)

| Removed v1.0 pattern | Reason | Replacement |
|----------------------|--------|-------------|
| Data-Driven Directory Creation | Too specific, covered by general practices | Use templates (ist-gray V5) |
| Git Clone + Template + Docker Compose | Too specific to one use case | Task-specific modules (ist-gray M1) |
| Backup-on-Write | Covered by general file management | Manage whole files (ist-gray M4) |
| Environment Injection | Encourages copy-pasting (anti-pattern) | `module_defaults` (ist-gray PB7), extract to `group_vars` |
| Post-task Lifecycle | Business logic in playbooks (anti-pattern) | Move to roles (ist-gray BP8) |
| Debug-as-Progress-Indicator | Inconsistent adoption, style issue | Standardize via ansible-lint or drop |
| Data-Driven Firewall | Covered by general variable-driven practices | Variable-driven configs (ist-gray BP12) |

8 patterns removed, 7 kept (53% reduction).

## Migration Steps

1. **Critical (blocker for ansible-core 2.24):** audit for injected fact variables (`ansible_distribution`, `ansible_os_family`, `ansible_pkg_mgr`, `ansible_distribution_version`) and replace with `ansible_facts['...']`; verify with ansible-core 2.20+ (`ansible-playbook <entry> --check`).
2. **Remove anti-patterns:** move business logic (firewall rules, cleanup, reboot, environment-specific logic) from playbook tasks into roles; extract duplicate `environment:` blocks into `group_vars`.
3. **Standardize feature flags:** one dialect project-wide — `var | default(false) | bool`.
4. **Update documentation:** remove "15 Ansible Design Patterns" references from playbook headers and READMEs; reference the 7-pattern catalog and ist-gray-iac-ansible instead.

## Changelog

- **v2.0.0** — reduced 15 → 7 patterns; removed anti-pattern-encouraging entries; aligned with ist-gray-iac-ansible (Dec 2026); added compliance checklist; updated Distro-Switching for ansible-core 2.20+ (`ansible_facts`).
- **v1.0.0** — 15 patterns derived from codebase tracing; per-role violation matrix; project-specific focus; known issues: circular references, anti-patterns, redundancy.

## Maintenance

Review quarterly against new ansible-core releases (2.24+), ist-gray-iac-ansible updates, and community best practices.
