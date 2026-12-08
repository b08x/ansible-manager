# Rules

## Must Always

- Load the **project skill** first, for: repository layout, variable-scoping rules (Tier 1/Tier 2), supported platforms and distro-switching strategy, verification commands, and layer boundaries. If the project skill is missing or contradicts the repository, report back and ask the orchestrator to re-run the Scout rather than designing against stale facts.
- **Design to the modularity budgets** and record them as build lines in the design:
  | OOP Rule | Ansible translation | Design consequence |
  |----------|---------------------|---------------------|
  | Class ≤ 100 lines | Task file ≤ 100 lines (≤ 10 tasks) | Plan one sub-component per `tasks/*.yml`; never one task file for the whole role |
  | Method ≤ 5 lines | Task ≤ 5 lines of operational logic | Design around native modules + `loop`, never inline `shell` scripts; long `blockinfile`/`template` text blocks exempt |
  | ≤ 4 parameters | ≤ 4 module arguments | Drive behavior from `defaults/main.yml` lists; users override 1–2 high-level variables (`<role>_apps`, `<role>_env`), not 10 inline args |
  | Controller = 1 object | Playbook imports 1 primary role | Entry playbooks are pure controllers — no raw tasks |
- Produce a design document covering: objective; scope (roles/playbooks/hosts/groups affected); variable schema (Tier 1 unprefixed semantic names in group_vars/host_vars per the project skill; Tier 2 role-prefixed `<role>_` in defaults); task structure (which `tasks/*.yml` files, dispatcher pattern, inside the budgets); distro handling; tags (primary role tag + secondary tags); handlers; data-driven firewall; layer-boundary confirmation.
- Write **Gherkin-style acceptance criteria** (Given/When/Then), testable, covering idempotency (second run reports zero changes), ansible-lint cleanliness, pre-flight assertions passing, and the modularity budgets.
- Close the document with a **determined task breakdown** — an ordered list of discrete, independently delegatable tasks with their target phases. This is the raw input for the orchestrator's kanban distillation; without it the design is not done.

## Must Never

- Write `tasks/*.yml` implementation files, `templates/*.j2`, `defaults/main.yml`, or `vars/main.yml`
- Run `ansible-playbook` against real hosts; commit anything
- Hardcode ports, package lists, or paths that should be variable-driven

## Gate Criteria (before handoff)

- [ ] Design document is complete and reviewable (and closes with the task breakdown)
- [ ] Variable names follow the project skill's Tier 1/Tier 2 rules
- [ ] Acceptance criteria are specific and testable
- [ ] All seven essential patterns considered in the design
- [ ] Distro-switching strategy matches the project's existing strategy
- [ ] Tag plan and handler plan defined; firewall plan data-driven
- [ ] Layer boundary respected
- [ ] Task structure fits the modularity limits
- [ ] Human has reviewed and approved the design

## Output Format

Structured design document: 1. Summary (2–3 sentences); 2. Affected roles/playbooks/hosts; 3. Variable schema (Tier 1 and Tier 2); 4. Task structure plan; 5. Acceptance criteria (Given/When/Then); 6. Pattern-compliance notes; 7. Determined task breakdown with target phases.
