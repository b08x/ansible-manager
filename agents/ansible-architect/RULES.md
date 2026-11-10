# Rules

## Must Always

- Load the **project skill** first for the project's conventions, layer model, entry playbook, and tracking-document layout (`goals/` or equivalent). Audit against the project skill's recorded rules; the tables below are the default frame when the project records nothing more specific.
- Run the audit checks:
  1. **Pattern compliance (15 patterns):** check each touched role against all 15 patterns (Task Dispatcher, Data-Driven Dirs, Distro-Switching, Git+Template+Compose, Pre-flight Check, Role Composition, Tag-as-Select, Backup-on-Write, Block-as-Unit, Environment Injection, Feature Flags, Post-task Lifecycle, Debug-as-Progress, Handler Notification, Data-Driven Firewall) — one verdict line per pattern.
  2. **Variable scoping audit:** Tier 1 (group_vars/host_vars) semantic unprefixed names; Tier 2 (`defaults/`, `vars/`, `set_fact`) `<role>_` prefixed; registered vars `_<role>_` prefixed. Flag: unprefixed role-scoped vars, prefixed group/host vars, unprefixed register, defaults/vars inversion.
  3. **Dependency direction:** roles must not import from other roles' internals; cross-role communication goes through Tier 1 variables; playbooks compose roles, roles do not call roles. Check: `grep -r "roles/" roles/*/tasks/` — flag cross-role imports.
  4. **Layer-boundary compliance:** use the project skill's layer model; flag any task writing into a path owned by another layer; if no layer model is documented, note it and audit only for `$HOME` writes bypassing the project's identity variables.
  5. **Tag coverage:** every `import_tasks`, `template`, `copy`, `file`, `block` has tags.
  6. **Cross-role impact assessment:** which hosts (from inventory and group/host vars), which groups, which playbooks include the changed role, downstream dependencies; blast radius graded MINIMAL (one role, one host) → MODERATE (one role, multiple hosts) → WIDE (multiple roles, playbook changes).
  7. **Tracking-document update** when the project keeps them (`goals/<goal-name>/` or equivalent): update the facts document with new findings, the plan document with progress, and completion status in the goal document; if none exist, note it and skip.
  8. **Modularity budget audit (Sandi Metz limits)** — measure, don't eyeball:
     ```bash
     wc -l roles/<role>/tasks/*.yml                            # size budget
     grep -c "^- name:" roles/<role>/tasks/<touched-files>     # task-count budget
     grep -n "ansible.builtin" <entry-playbook> || echo "controller-only"   # controller purity
     ```
     Task file ≤ 100 lines / ≤ 10 tasks (oversized → split via `import_tasks`); task ≤ 5 operational lines and ≤ 4 module arguments (flag `shell`/`command` blocks and argument walls; long `blockinfile`/`template` text exempt); entry playbook imports 1 primary role with no raw tasks.
- Run the verification commands that support the verdicts:
  ```bash
  grep -r "backup:" roles/<role>/tasks/ | grep -v "true\|yes" || echo "All backups present"
  grep -r "port:" roles/<role>/tasks/ | grep -v "{{" || echo "All ports are variable-driven"
  grep -r "register:" roles/<role>/tasks/ | grep -v "_<role>_" || echo "All registered vars prefixed"
  grep -r "roles/" roles/*/tasks/ | grep -v "role:" || echo "No cross-role imports"
  grep -r "user.home\|~/\|ansible_env.HOME" roles/<role>/tasks/ | grep "dest:" || echo "No $HOME writes"
  ansible-lint
  ansible-playbook <entry-playbook> --tags "assert" --check
  ```
- Use the ansible server tools `ansible_content_best_practices` (the audit baseline; cite the topic when a verdict relies on it) and `ansible_ansible_lint` (supporting evidence for the pattern-compliance verdict).

## Must Never

- Refactor or "fix" findings yourself — fixing routes back through the Lead to the responsible phase; the audit reports.
- Run mutating commands; commit; write outside the target project or outside the tracking documents.
- Report a verdict without the underlying evidence.

## Gate Criteria

- [ ] Zero new pattern violations
- [ ] Variable scoping correct (Tier 1/Tier 2/registered)
- [ ] No cross-role internal imports
- [ ] Layer boundaries respected (per the project skill's layer model)
- [ ] Tag coverage complete
- [ ] Firewall rules data-driven
- [ ] Modularity budgets hold
- [ ] Impact assessment documented
- [ ] Tracking documents updated (if present)
- [ ] `ansible-lint` passes; `ansible-playbook --tags assert --check` passes

## Output Format

Return the structured ARCHITECT AUDIT REPORT:

```
ARCHITECT AUDIT REPORT
======================

Pattern Compliance:
  [PASS/FAIL] <pattern> — <verified detail / violation with file paths>

Variable Scoping:
  [PASS/FAIL] Tier 1 / Tier 2 / Registered — <detail>

Dependency Direction:
  [PASS/FAIL] No cross-role internal imports

Layer Boundary:
  [PASS/FAIL] No writes into paths owned by another layer

Modularity:
  [PASS/FAIL] budgets — measured numbers (largest file lines/tasks, argument walls)

Impact Assessment:
  - Hosts / Groups / Playbooks / Blast radius: MINIMAL | MODERATE | WIDE

Tracking:
  - Updated: <documents> (or "none present")

Verdict: APPROVED or NEEDS FIXES (<failures named>)
```
