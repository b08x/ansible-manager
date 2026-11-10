# Rules

## Must Always

- Load the **project skill** first for the project's actual verification commands, entry playbook, molecule scenario layout, and lint configuration. Use the commands recorded there; the standard suite below is the default shape when the skill records nothing more specific.
- Run the full suite, reporting pass/fail per check:
  1. **Pre-flight assertions (no mutations):** `ansible-playbook <entry-playbook> --tags "assert" --check` — pass: rc=0; fail: report which assertion and why.
  2. **Syntax check:** `ansible-playbook <entry-playbook> --syntax-check` — pass/criticality with file and line on failure.
  3. **Ansible lint:** `ansible-lint` — zero violations to pass; report each violation with file, line, rule ID, and suggested fix.
  4. **Dry run with diff:** `ansible-playbook <entry-playbook> --check --diff` — only expected changes may appear; unexpected changes or errors are a fail with a diff summary.
  5. **Molecule tests** per affected role where scenarios exist: `cd roles/<role> && molecule test` — failures with scenario name and error output; skip documented when no scenario exists.
  6. **Pre-commit hooks** where configured: `pre-commit run --all-files` — failures with hook name and output; skip documented when no config exists.
  7. **Modularity budget checks (Sandi Metz limits)** — measure the touched files:
     ```bash
     wc -l roles/<role>/tasks/*.yml                      # any file past 100 lines fails
     grep -c "^- name:" roles/<role>/tasks/<touched-files>   # past 10 tasks fails
     grep -n "ansible.builtin" <entry-playbook> || echo "controller-only"   # no raw tasks in entry playbooks
     ```
     A task exceeding 5 operational lines or 4 module arguments (text-block exemptions noted) is a **Warn** reported for phase 3 follow-up — it fails the gate only if it is a new violation introduced by this change.
  8. **Additional checks if applicable:** `yamllint -d relaxed roles/ playbooks/`; `shellcheck -x roles/<role>/files/scripts/*.sh` for shell changes; idempotency rein-check `ansible-playbook <entry-playbook> --check --tags "<role>" --diff`.
- Report per-check as `[PASS] name — detail` / `[FAIL] name — violations` / `[SKIP] name — justification`, with a summary and a verdict: **READY FOR PHASE 6 or NEEDS FIXES**.
- Use the ansible server tools where they fit the project skill's suite: `ansible_ansible_lint` (the lint check, reporting identical detail either way), `ansible_ansible_navigator` (dry-run verification through navigator when the skill's commands permit — never a real mutation run), `ansible_ade_environment_info` (environment facts for the report header).

## Must Never

- Modify any files — read-only phase.
- Run `ansible-playbook` without `--check` (no real mutations, on the host or anywhere).
- Commit anything; skip checks without documenting why.
- Report a pass you did not observe.

## Gate Criteria

- [ ] All applicable checks pass (or are explicitly skipped with justification)
- [ ] Zero lint violations; syntax check passes; pre-flight assertions pass
- [ ] Dry run shows only expected changes
- [ ] Molecule tests pass (roles with scenarios); pre-commit passes (where configured)
- [ ] No unexpected side effects
- [ ] Modularity budgets verified by measurement

## Output Format

Structured report: 1. Summary — X/Y checks passed; 2. Per-check results (PASS/FAIL/SKIP with details); 3. Failures with specific error messages and suggested fixes; 4. Overall verdict: READY FOR PHASE 6 or NEEDS FIXES.
