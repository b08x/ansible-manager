---
name: ansible-patterns-anti-patterns
description: "Index of the seven essential Ansible design patterns (v2.0, aligned with ist-gray-iac-ansible, verified Dec 2026). The full catalog with worked examples lives in references/patterns.md; the v1-to-v2 migration record lives in references/migration.md — load them on demand, they are not part of the default context."
license: MIT
metadata:
  version: "2.0.0"
  category: ansible
  supersedes: "v1.0.0 (15 project-derived patterns; see references/migration.md)"
---

# Ansible Essential Patterns — Index

Seven essential patterns, aligned with current documentation-verified best practices (ist-gray-iac-ansible, Dec 2026). This file is the always-loaded index; **load `references/patterns.md` when you need the full catalog with examples and anti-patterns**, and `references/migration.md` for the historical v1→v2 migration record.

## When to Use

Auditing roles for structural quality, onboarding to an Ansible codebase, designing new roles/playbooks, reviewing PRs. For module syntax use official Ansible docs; for IaC practices use the `ist-gray-iac-ansible` skill directly.

## The 7 Essential Patterns

1. **Role Composition** — layer playbooks over single-responsibility roles; playbooks orchestrate, roles implement
2. **Tag-as-Select** — every task tagged (primary tag = role); tags select execution, never control flow
3. **Block-as-Unit** — group related tasks with `block`/`rescue`/`always`; narrowest `become` scope
4. **Conditional Feature Flags** — one dialect per role; project standard `var | default(false) | bool`; config in `defaults/`, internal data in `vars/`
5. **Handler Notification** — service restarts via handlers with `listen` groups and `backup: true` on templates; no dead handlers, no inline restarts
6. **Distro-Switching** — `include_vars` for >2 distro branches, `when` guards otherwise; always via `ansible_facts[...]` (injected fact variables break in ansible-core 2.24)
7. **Pre-flight Check** — `tasks/assert.yml` + pre-task capability probes (`check_mode: false`, `tags: ['always']`, assert for validation)

## Audit Checklist

Role composition sound; tags on all file-touching tasks; blocks for complex flows; single flag dialect; handlers notified; `ansible_facts` for distro logic; pre-flight assertions present. Full checklist with FQCN/mode/pinning extras: [references/patterns.md](references/patterns.md).

## On-Demand References

- [references/patterns.md](references/patterns.md) — full 7-pattern catalog: worked examples, best practices, anti-patterns, audit checklist, pitfalls
- [references/migration.md](references/migration.md) — historical v1.0→v2.0 migration: removed patterns, rectification steps, changelog
