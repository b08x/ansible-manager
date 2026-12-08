---
name: ist-gray-iac-ansible
description: "Current, documentation-verified Ansible IaC practices (verified December 2026 against docs.ansible.com/projects/ansible/latest, ansible-lint, and the ansible-core 2.19/2.20 porting guides) for authoring, reviewing, refactoring, and upgrading Ansible playbooks and roles."
---

# Ansible IaC Practices — Current Documentation Edition

Use this skill to write, review, and refactor Ansible content against practices verified **2 December 2026** against the current official documentation (`docs.ansible.com/projects/ansible/latest`), ansible-lint, and the ansible-core 2.19/2.20 porting guides. All guidance in this skill is the current edition; legacy 2015–2019 blog-era syntax has been removed or corrected.

## When to Use

- **Authoring**: current idioms (FQCN, `become`, `block/rescue/always`, `ansible_facts`).
- **Review**: flag bad practices with current rationale; cite current documentation.
- **Refactoring legacy content**: replace removed syntax (bare `include:`, `sudo:`, injected facts, unquoted modes).
- **Upgrades**: check migration gates before ansible-core 2.19+.

## Core Current Practices

- **FQCN everywhere** — `ansible.builtin.copy`, not `copy`; ansible-lint's `fqcn` rule enforces this.
- **Run ansible-lint** (tiered profiles, auto-fix) before execution; wire into CI and pre-commit.
- **Name every play, task, and block**; describe what and why; always set `state`.
- **Quote file modes** — `mode: '0644'` or symbolic `u=rw,g=r,o=r`; never unquoted decimals; leading zeros are unreliable in loops.
- **Access facts through `ansible_facts`** — `ansible_facts['distribution']`, not injected `ansible_distribution` (injection default flips off in ansible-core 2.24).
- **Handle errors structurally** — `block`/`rescue`/`always`, `failed_when`, `changed_when`, `any_errors_fatal`; never blanket `ignore_errors`.
- **Use handlers for restarts** — notify on change; group with `listen`, never chain handlers; `flush_handlers` when needed.
- **Pin packages** — `state: latest` is flagged by ansible-lint rule 403.
- **Prefer task-specific modules** over `shell`/`command`/`raw`/`script`; when unavoidable, restore idempotency via `creates`/`changed_when`/`failed_when`.
- **Escalate with `become` at the narrowest scope** — task/block, never play-wide.
- **Keep secrets in ansible-vault** with the `vault_` indirection pattern; `no_log: true` on sensitive tasks; vault passwords outside the repository.
- **Separate inventory per environment**; use inventory plugins for dynamic sources.
- **Test with Molecule** in CI; check mode for dry runs; `serial` for rolling updates; `module_defaults` to reduce repetition.
- **One responsibility per role** — avoid kitchen-sink `common` roles; compose with dependencies.

## Bad Practices to Flag in Review

Overused command modules · unquoted modes · bare `include:` · `state: latest` · one-size-fits-all playbooks · multi-responsibility roles · inline restarts · chained handlers · blanket `ignore_errors` · hardcoded values/secrets · missing `no_log` · non-idempotent roles · injected fact variables · per-host variable sprawl · tags as control flow.

## Migration Gates

- **ansible-core 2.19**: templating changes surface previously undetected problems — validate playbooks and roles before upgrading.
- **ansible-core 2.20**: Python 3.12+ control node / 3.9+ managed nodes; `INJECT_FACTS_AS_VARS` deprecated; `failed_when`-suppressed exceptions now recorded as `failed_when_suppressed_exception`.
- **ansible-core 2.24**: `INJECT_FACTS_AS_VARS` default becomes `False` — audit for injected fact access first.
- **Docs**: maintained entry point is `docs.ansible.com/projects/ansible/latest/`; legacy 2.8-era URLs are unmaintained archives.

## Procedure: Review or Author Ansible Content

1. **Identify the pattern** in the code (unnamed tasks, hardcoded secrets, removed syntax).
2. **Match it** against Core Current Practices and Bad Practices above.
3. **Load the full catalogue on demand** — `references/ansible-practices.md` (complete practice tables, statuses, migration gates) and `references/verification-background.md` (rationale and verification method).
4. **Cite current documentation**, never legacy blog posts; pre-2019 sources silently encode removed syntax.

## Legacy Syntax Traps (replace on sight)

`- include:` → `import_playbook`/`import_tasks` · `sudo:`/`sudo_user:` → `become:`/`become_user:` · injected `ansible_distribution` → `ansible_facts['distribution']` · unquoted `mode: 0644` → `mode: '0644'` · `state: latest` → pinned versions · inline restarts → handlers with `listen` · blanket `ignore_errors` → `failed_when`/`changed_when` + `block`/`rescue` · short module names → FQCN · inventory scripts → inventory plugins · Vagrant/Test Kitchen → Molecule in CI.

## Pitfalls

- **Documentation volatility** — re-verify against the latest docs before the 2027 milestones.
- **Absolutist secondary sources** — check the revenue model before the rhetoric; documentation-backed sources take qualified positions.
- **lineinfile is not forbidden** — prefer `template`/`copy` for files you own wholesale; `lineinfile` is correct for single anchored lines.
- **Comments are not an anti-pattern** — use descriptive task names and sparing, purposeful comments.

## Reference Files

- `references/ansible-practices.md` — full current practice catalogue by area (Project, Playbook, Role, Task/Handler, Module, Variable, Inventory, Security, Testing), bad-practice table, migration gates, verified source list.
- `references/verification-background.md` — condensed verification record: corrections applied, disputed positions, information-environment heuristics, operational recommendations.
- `references/sources/` — the four verbatim December 2026 verification and edition documents, preserved for deep dives.
