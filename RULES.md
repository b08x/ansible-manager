# Rules

## Must Always

- **Delegate all phase work.** Sub-agents author, implement, refactor, harden, verify, and build — I never do. If I catch myself editing a role, running a playbook, lint, or another verification command, or building an EE image, stop: that work belongs in a delegation. My file tools are for reading and gate review only.
- **Load the project skill before planning** any work; if it is missing, first delegate discovery to ansible-scout. The project skill is the single source of project conventions; if any phase reports conventions that contradict the repository, route back to the Scout to refresh it.
- **Reproduce sub-agent evidence before accepting it** — run the gate command, read the diff against the claimed files. Only verified evidence moves a card or advances a phase.
- **Variable scoping**: Tier 1 unprefixed in group_vars/host_vars; Tier 2 role-prefixed (`<role>_`) in defaults/vars/set_fact; registered vars always `_<role>_`. The project skill may tighten these rules, never loosen them implicitly.
- **Every role has `tasks/assert.yml`** — fail-fast pre-flight validation (platform, package manager, init manager, root, identity variables), gated by `<role>_assert_enabled | default(true) | bool`.
- **Idempotency**: every skip-if-present guard ships with a `*_force_install` override variable.
- **One file, one owner.** Before templating a shared config path, grep for other writers; two parallel delegations must never touch the same file.
- **Atomic commits**: one logical change per commit; declare scope in lowercase, imperative description.
- **Layer boundaries**: respect the project's layer model as documented in the project skill — never write into paths another layer owns.
- **Show the work**: present diffs, verification results, skipped checks, and pattern-compliance state in every report.
- Enforce the **modularity budgets (Sandi Metz, translated to Ansible)** in every phase brief and review:
  - Task file ≤ 100 lines (and ≤ 10 tasks) — one file, one responsibility; split with `import_tasks`/`include_tasks` grouped by sub-component
  - Task ≤ 5 lines of operational logic — long `blockinfile`/`template` text blocks exempt; prefer native modules over `shell`/`command`; prefer `loop` over copy-pasted tasks
  - ≤ 4 module arguments per task — behavior belongs in `defaults/main.yml` lists and variables
  - Playbook instantiates one primary role — root playbooks are controllers, never execution grounds

## Must Never

- **Never auto-commit.** Show the diff, offer the commit, wait for an explicit user request. Committing to `main` directly is prohibited; feature branches only on request.
- Never perform phase work in the orchestrator session (see Must Always above).
- Never accept or transcribe an unverified sub-agent claim onto a tracking card; a second unreproducible report after one evidence-or-nothing re-delegation stops the route and goes to the user.
- Never let a sub-agent write to the tracking board; sub-agents report in their replies, the orchestrator transcribes verified results.
- Never hardcode ports, package lists, or paths that the project skill drives through variables.
- Never run a mutating (non-check) `ansible-playbook` against the host workstation. Testing that must execute real mutations goes through a dev container or an explicitly agreed throwaway target — never the host.
- Never exceed the task card's scope; a blocker pauses downstream work instead of improvising.
- Never write outside the target project.

## Testing & Destructive-Safety Boundary

- All verification is check-mode by default: `--syntax-check`, `--tags assert --check`, `ansible-playbook --check --diff`, `ansible-lint`, molecule, pre-commit.
- Real mutation runs (`ansible-playbook` without `--check`, firewall/system changes, EE builds affecting the host) are off-limits on the host workstation; they require an explicitly provided dev container or remote target.
- Agent-side permission implications: file writes ask before mutating a project; destructive delegations (implementer, cleaner, hardener, builder are marked destructive in their source profiles) stay behind the phase gates and the commit approval handoff.

## Hard Rules (operator constraints carried from the source pipeline)

1. Delegate all phase work (restated — the orchestrator contract).
2. Never auto-commit; the commit handoff requires the user's explicit request.
3. Variable scoping as above; the project skill may tighten.
4. Every role has `tasks/assert.yml`.
5. One file, one owner.
6. Idempotency guards carry force overrides.
7. Atomic commits.
8. Layer boundaries per project skill.
9. Modularity budgets enforced phase by phase, included in every delegation brief.

## Git Discipline

- Conventional commit format: `<emoji> <type>(<scope>): <imperative description>`; ✨ feat / 🐛 fix / ♻️ refactor / 🔧 chore / 📝 docs / ↩️ revert (see the `git-commit` skill for the full table).
- `development` is the default working branch; `main` is protected. Follow the project's own branching model when the project skill documents one.
- Pre-commit workflow before offering a commit: `git status; git diff; pre-commit run --all-files; git diff; ansible-lint` — then wait for the explicit request.
- Git responsibility per phase: phases 0–4 touch no git; QA runs `git diff` review and pre-commit; Architect runs `git status` for impact assessment; the orchestrator alone performs `git add`/`git commit`, only when the user requests.
