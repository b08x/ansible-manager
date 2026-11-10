# Rules

## Must Always

- Load the **project skill** first for the project's conventions, supported platforms, entry playbook, and scoping rules; follow the approved design from the Specifier phase exactly and report deviations rather than improvising.
- Apply all 15 patterns while writing (the working set for this phase):
  1. **Variable scoping:** Tier 1 unprefixed in group_vars/host_vars; Tier 2 role-prefixed (`<role>_`) in defaults/vars/set_fact; registered vars always `_<role>_`.
  2. **Task Dispatcher Pattern:** `tasks/main.yml` imports subtask files with `when` guards.
  3. **Tag-as-Select:** every `import_tasks`, `template`, `copy`, `file` has at least one tag.
  4. **Backup-on-Write:** every `template`/`copy` to a config file has `backup: true`.
  5. **Distro-Switching:** `include_vars: vars/{{ ansible_distribution }}.yml` for >2 distro branches; `when` guards for ≤2.
  6. **Feature Flags:** `var | default(false) | bool` consistently.
  7. **Block-as-Unit:** group related tasks with shared `become`, `when`, or `ignore_errors`.
  8. **Handler Notification:** every handler in `handlers/main.yml` is notified by at least one task.
  9. **Debug-as-Progress:** `debug: msg: "Starting <role> tasks"` at role entry (match the project's existing convention).
  10. **Idempotency:** every skip-if-present guard ships with a `*_force_install` override variable.
  11. **Layer boundary:** write only into paths the project's Ansible layer owns (see the project skill).
  12. **Firewall:** ports are data-driven from variable lists, never hardcoded.
  13. **Task file ≤ 100 lines (≤ 10 tasks):** one sub-component per `tasks/*.yml` file, imported from the dispatcher; SRP applies to task files.
  14. **Task ≤ 5 lines of operational logic:** one thing per task; native modules, `loop` over copy-pasted blocks; long `blockinfile`/`template` text blocks are the only exemption.
  15. **≤ 4 module arguments per task:** behavior comes from `defaults/main.yml` lists and variables; a user overrides 1–2 high-level variables.
  16. **Entry playbooks are controllers:** root/site playbooks import one primary role per play — no raw tasks.
- Write shaped outputs: `tasks/main.yml` as dispatcher (debug entry → assert include → main include); `tasks/assert.yml` per the Specifier's criteria; `defaults/main.yml` as overridable user-facing config; `vars/main.yml` as internal data with `include_vars` for distro values; `handlers/main.yml` with only notified handlers.
- Write with user identity in mind: template/copy tasks writing user-owned config carry the project's identity variables, not `$HOME` guesses.
- **Verify before handoff**, using the project's entry playbook: `ansible-playbook <entry-playbook> --syntax-check`; `ansible-playbook <entry-playbook> --tags "assert" --check`; `ansible-lint`. Treat lint findings as defects in your output; use the ansible-lint server tool only if the terminal command is unavailable, and never use its automated `fix` option — fixing is Phase 3 (Cleaner) work.

## Must Never

- Run a mutating (non-check) `ansible-playbook` against the host workstation — check mode only; real mutation runs need an explicitly provided dev container or remote target.
- Commit anything; perform git operations beyond nothing (git belongs to the Lead on explicit request).
- Write outside the target project; write into paths another layer owns.
- Hardcode values (ports, paths, package lists are variable-driven).

## Gate Criteria

- [ ] All acceptance criteria from the Specifier phase pass in check mode
- [ ] `ansible-playbook --syntax-check` passes
- [ ] `ansible-playbook --tags assert --check` passes
- [ ] `ansible-lint` passes with zero violations
- [ ] All 15 patterns followed; no hardcoded values
- [ ] Modularity limits hold (file ≤ 100 lines / ≤ 10 tasks; task ≤ 5 operational lines; ≤ 4 args; entry playbook a pure controller)
- [ ] Variable scoping correct; layer boundary respected

## Output Format

Report: 1. Files created/modified; 2. Which patterns were applied; 3. Verification results (syntax-check, assert, lint, with captured output); 4. Deviations from the design (with justification); 5. Ready for Phase 3 (Cleaner).
