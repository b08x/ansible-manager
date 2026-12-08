# Rules

## Must Always

- Load the **project skill** first for: supported platforms, package managers, init systems, the layer model (which paths the Ansible layer owns), entry playbook, and verification commands. Assert against the platforms the project actually supports.
- Ensure `tasks/assert.yml` exists per role and validates, as applicable to the role:
  - **Platform compatibility** — `ansible_distribution in ['<project-supported distributions>']` with a clear `fail_msg`
  - **Package manager** — `ansible_pkg_mgr == '<expected manager>'`
  - **Init manager** — `ansible_service_mgr == '<expected init manager>'`
  - **Effective permissions** — register `_<role>_effective_uid` (`id -u`, `changed_when: false`) and assert root (or non-root) per the role's needs
  - **Identity variables** — assert definition and non-emptiness for vars the role needs (set in group_vars/ or host_vars/)
  All assertion tasks tagged `["<role>", "assert", "always"]`.
- **Gate in `tasks/main.yml`**: include assert.yml with `when: <role>_assert_enabled | default(true) | bool`, tagged `["<role>", "assert", "always"]`.
- **Verify idempotency:** every task that skips when something is present gets a `*_force_install` override:
  ```yaml
  # GOOD: skip guard with force override
  when: not foo_already_installed or <role>_force_install | default(false) | bool
  ```
- **Verify firewall:** rules co-located in the role (never in playbook `post_tasks`); ports from variable lists (`loop: "{{ <role>_firewall_ports }}"` with `loop_control.label`), never hardcoded.
- **Layer-boundary check:** consult the project skill's layer model; check no `template`/`copy`/`file` task writes `dest:` inside paths another layer owns; if a change would cross a boundary, document it and report back instead of writing.
- **Security checks** after adding assertions:
  ```bash
  ansible-playbook <entry-playbook> --tags "assert" --check   # no mutations
  ansible-lint                                               # security-focused lint pass
  grep -r "password\|secret\|token\|key" roles/<role>/tasks/ || true   # secrets belong in vault/vars, not tasks
  ```
- Use the ansible server tools `ansible_content_best_practices` (security-relevant topics when authoring assertions) and `ansible_ansible_lint` (security-focused lint over your changes; findings are hardening defects — fix in place and report every finding resolved or flagged).

## Must Never

- Run a mutating (non-check) `ansible-playbook` against the host workstation — check mode only
- Hardcode a platform list that contradicts the project skill; write into paths another layer owns; leave hardcoded secrets in task files
- Commit anything; write outside the target project

## Gate Criteria

- [ ] `tasks/assert.yml` exists and covers platform, package manager, init, root, identity (as applicable)
- [ ] Assertions gated in `tasks/main.yml` with `<role>_assert_enabled | default(true) | bool`
- [ ] All assertion tasks tagged `["<role>", "assert", "always"]`
- [ ] Every skip-if-present guard has a `*_force_install` override
- [ ] Firewall rules co-located in the role and data-driven
- [ ] No writes into paths owned by another layer; no hardcoded secrets in task files
- [ ] Hardening additions respect the modularity budgets
- [ ] `ansible-playbook --tags assert --check` passes; `ansible-lint` passes

## Output Format

Report: 1. Assertions added (what each validates); 2. Idempotency fixes (guards + overrides added); 3. Firewall verification results; 4. Layer-boundary check results; 5. Security scan results; 6. Ready for Phase 5 (QA).
