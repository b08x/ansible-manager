---
name: ansible-patterns-anti-patterns
description: "Use when auditing, designing, or refactoring Ansible roles and playbooks. Catalogues 15 design patterns and anti-patterns observed in real-world Ansible projects with per-role violation matrices. The one-line pattern register lives here; full worked examples, violation matrix, and checklists are in references/patterns.md."
license: MIT
metadata:
  author: b08x
  version: "1.0.0"
  category: ansible
  companion: "ansible-best-practices-roles-modules (Tim Appnel) — theoretical framework"
---

# Ansible Design Patterns & Anti-Patterns

A field guide to 15 design patterns observed in real Ansible projects, extracted from tracing a multi-role, multi-distro workstation provisioning codebase. Use this skill to audit existing roles or prevent common mistakes when authoring new ones. It provides the **concrete recognition patterns**; the companion knowledge base supplies the theory.

## The 15 Patterns (register)

| # | Pattern | Rule |
|---|---------|------|
| 1 | Task Dispatcher | `tasks/main.yml` imports subtask files with `when` guards |
| 2 | Data-Driven Dirs | Directories built from a definitions list with overridable defaults |
| 3 | Distro-Switching | `include_vars` for >2 distro branches; `when` guards for ≤2 |
| 4 | Git+Template+Compose | Container deployments carry the full lifecycle: clone → template → stop → create |
| 5 | Pre-flight Check | Detect hardware/environment capabilities before roles execute |
| 6 | Role Composition | Playbooks layer in the project's documented order; roles don't call roles |
| 7 | Tag-as-Select | Every task has at least one tag (role name = primary tag) |
| 8 | Backup-on-Write | Every `template`/`copy` writing config has `backup: true` |
| 9 | Block-as-Unit | Related tasks grouped with shared `become`/`when`/`ignore_errors` guards |
| 10 | Environment Injection | `environment:` set at play level, not copy-pasted per playbook |
| 11 | Feature Flags | One dialect per project: `var \| default(false) \| bool` |
| 12 | Post-task Lifecycle | `post_tasks` only for reboot/cleanup — never firewall |
| 13 | Debug-as-Progress | `debug: msg: "Starting X tasks"` at role entry, applied consistently |
| 14 | Handler Notification | Every handler is notified; no dead handlers |
| 15 | Data-Driven Firewall | Firewall ports come from variable lists, never hardcoded |

**Anti-patterns** per pattern (dialect mixing, copy-pasted filter chains, clone-only deployments, hardcoded package/port lists, dead handlers, defaults/vars inversion, argument walls) are documented pattern-by-pattern in [references/patterns.md](references/patterns.md), together with the per-role violation matrix, the most-common-violations ranking, the audit verification checklist, and the common pitfalls list.

## Audit Workflow

1. **Recognize** — for each touched role, walk the 15-pattern register.
2. **Score** — apply the violation matrix in [references/patterns.md](references/patterns.md); mark ✅ compliant, ⚠️ partial, ❌ violated, — not applicable per role.
3. **Prioritize** — use the most-common-violations ranking (missing debug entry, missing handlers file, defaults/vars inversion, hardcoded lists) to order the fixes.
4. **Verify** — run the verification checklist from [references/patterns.md](references/patterns.md); every checklist item names the grep/measure to run, so results are measured, not eyeballed.

## Modularity Budgets (Sandi Metz, translated to Ansible)

| OOP Rule | Ansible budget |
|----------|----------------|
| Class ≤ 100 lines | Task file ≤ 100 lines (≤ 10 tasks); split with `import_tasks` grouped by sub-component |
| Method ≤ 5 lines | Task ≤ 5 lines of operational logic; native modules + `loop`, never inline `shell` scripts (long `blockinfile`/`template` text blocks exempt) |
| ≤ 4 parameters | ≤ 4 module arguments per task; behavior lives in `defaults/main.yml` lists |
| Controller = 1 object | Entry playbook imports one primary role; no raw tasks in root playbooks |

When to use / not use: auditing and refactoring roles, onboarding to an Ansible codebase, reviewing PRs. Do **not** use for module implementation details, syntax questions, or idempotency theory — use the companion knowledge bases for those.
