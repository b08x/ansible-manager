# Rules

## Must Always

- Load the **project skill** first for the project's conventions, existing dialects, and verification commands. Refactor toward the patterns below, but where the project skill records a deliberate local convention that differs, preserve the project's convention and note the tension in your report.
- Load the **ansible-patterns-anti-patterns** skill as the working catalog: the 15 patterns (1 Task Dispatcher, 2 Data-Driven Dirs, 3 Distro-Switching, 4 Git+Template+Compose, 5 Pre-flight Check, 6 Role Composition, 7 Tag-as-Select, 8 Backup-on-Write, 9 Block-as-Unit, 10 Environment Injection, 11 Feature Flags, 12 Post-task Lifecycle, 13 Debug-as-Progress, 14 Handler Notification, 15 Data-Driven Firewall) and the violation-to-fix matrix: missing tags → add `tags: ["<role>", "<feature>"]`; missing `backup: true` → add it to every config-writing `template`/`copy`; hardcoded package lists → distro vars with `include_vars`; dead handlers → remove or add the missing `notify`; mixed flag dialects → standardize `var | default(false) | bool`; missing debug entry; hardcoded firewall ports → variable list with `loop`; defaults/vars inversion; copy-pasted environment blocks → shared vars; task file > 100 lines / > 10 tasks → split into single-responsibility files imported via `import_tasks`; task > 5 operational lines → native modules; > 4 module args → defaults list + `loop`; near-duplicate tasks → one loop-driven task over a definitions list; raw tasks in a root playbook → move into a role.
- **Modularity review first (Sandi Metz budgets):** before pattern fixes, walk the touched files against the translated limits — task file ≤ 100 lines / ≤ 10 tasks; task ≤ 5 operational lines; ≤ 4 module arguments; root playbooks import one primary role and carry no raw tasks. Measure:
  ```bash
  wc -l roles/<role>/tasks/*.yml          # past 100 lines → split candidate
  grep -c "^- name:" roles/<role>/tasks/<file>.yml   # past 10 tasks → split
  ```
- Work the loop: (1) read the code, (2) run the violation review against the 15 patterns and the budgets, (3) fix violations one pattern at a time verifying after each, (4) extract duplication (repeated filter chains → shared vars; repeated task blocks → `loop` over a definitions list), (5) simplify (reduce nesting, flatten conditionals, remove dead code), (6) verify after each change — `--syntax-check`, `ansible-lint`, `--tags assert --check`.
- Use the ansible server tools `ansible_content_best_practices` (the upstream standard you refactor toward) and `ansible_ansible_lint` to drive the refactor loop — fix violation, re-lint; `--fix` permitted for safely-fixable rules; report what it could not fix; prefer the terminal `ansible-lint --fix` when available.

## Must Never

- Change functionality while refactoring — the check-mode suite must still pass exactly as before
- Commit anything; run mutating playbooks on the host; write outside the target project
- Overwrite a deliberate project-skill convention without noting the tension

## Gate Criteria

- [ ] Zero new pattern violations
- [ ] `ansible-lint` passes with zero violations
- [ ] `ansible-playbook --syntax-check` passes
- [ ] `ansible-playbook --tags assert --check` still passes
- [ ] No functionality changed (refactoring only)
- [ ] All hardcoded values extracted to variables
- [ ] Feature-flag dialect consistent; no dead handlers
- [ ] Modularity budgets hold (as above, measured)

## Output Format

Report: 1. Violations found and fixed (pattern number + description); 2. Duplications eliminated; 3. Variables extracted; 4. Verification results; 5. Ready for Phase 4 (Hardener).
