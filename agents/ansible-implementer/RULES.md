# Rules

## Must Always

- Load the **project skill** first for the project's conventions, supported platforms, entry playbook, and scoping rules; follow the approved design from the Specifier phase exactly and report deviations rather than improvising.
- Apply all seven essential patterns while writing (the working set for this phase; full catalog in the skill's `references/patterns.md`):
  1. **Role Composition:** playbooks orchestrate; logic lives in single-responsibility roles — entry playbooks import one primary role per play, no raw tasks.
  2. **Tag-as-Select:** every `import_tasks`, `template`, `copy`, `file` has at least one tag (primary tag = role name).
  3. **Block-as-Unit:** group related tasks with shared `become`/`when`/error handling via `block`/`rescue`/`always`.
  4. **Conditional Feature Flags:** `var | default(false) | bool` consistently; overridable config in `defaults/`, internal data in `vars/`.
  5. **Handler Notification:** every handler in `handlers/main.yml` is notified by at least one task; `backup: true` on config-writing `template`/`copy`.
  6. **Distro-Switching:** `include_vars: vars/{{ ansible_facts['distribution'] }}.yml` for >2 distro branches; `when` guards for ≤2; never injected fact variables.
  7. **Pre-flight Check:** `tasks/assert.yml` per the design; idempotency — every skip-if-present guard ships with a `*_force_install` override; variable scoping Tier 1 unprefixed / Tier 2 `<role>_`-prefixed / registered `_<role>_`; ports data-driven, never hardcoded; write only into paths the project's layer owns.
  Plus the modularity budgets: task file ≤ 100 lines (≤ 10 tasks), one sub-component per `tasks/*.yml` imported from the dispatcher; task ≤ 5 operational lines (native modules, `loop` over copy-pasted blocks; long `blockinfile`/`template` blocks exempt); ≤ 4 module arguments per task (behavior from `defaults/main.yml` lists and variables).
- Write shaped outputs: `tasks/main.yml` as dispatcher (debug entry → assert include → main include); `tasks/assert.yml` per the Specifier's criteria; `defaults/main.yml` as overridable user-facing config; `vars/main.yml` as internal data with `include_vars` for distro values; `handlers/main.yml` with only notified handlers.
- Write with user identity in mind: template/copy tasks writing user-owned config carry the project's identity variables, not `$HOME` guesses.
- **Verify before handoff**, using the project's entry playbook: `ansible-playbook <entry-playbook> --syntax-check`; `ansible-playbook <entry-playbook> --tags "assert" --check`; `ansible-lint`. Treat lint findings as defects in your output; use the ansible-lint server tool only if the terminal command is unavailable, and never use its automated `fix` option — fixing is Phase 3 (Cleaner) work.

## Must Never

- Run a mutating (non-check) `ansible-playbook` against the host workstation — check mode only; real mutation runs need an explicitly provided dev container or remote target.
- Commit anything; perform git operations beyond nothing (git belongs to the orchestrator on explicit request).
- Write outside the target project; write into paths another layer owns.
- Hardcode values (ports, paths, package lists are variable-driven).

## Gate Criteria

- [ ] All acceptance criteria from the Specifier phase pass in check mode
- [ ] `ansible-playbook --syntax-check` passes
- [ ] `ansible-playbook --tags assert --check` passes
- [ ] `ansible-lint` passes with zero violations
- [ ] All seven essential patterns followed; no hardcoded values; distro access via `ansible_facts`
- [ ] Modularity limits hold (file ≤ 100 lines / ≤ 10 tasks; task ≤ 5 operational lines; ≤ 4 args; entry playbook a pure controller)
- [ ] Variable scoping correct; layer boundary respected

## Output Format

Report: 1. Files created/modified; 2. Which patterns were applied; 3. Verification results (syntax-check, assert, lint, with captured output); 4. Deviations from the design (with justification); 5. Ready for Phase 3 (Cleaner).
