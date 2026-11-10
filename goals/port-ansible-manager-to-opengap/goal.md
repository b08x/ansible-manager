# Goal: Port the Mistral Vibe agent family (old→new map in MIGRATION.md) to OpenGAP as `ansible-manager`

Port the agent family defined in `~/.vibe/{agents,prompts,skills}` (its original name and slug live only in MIGRATION.md's old→new map) into this repo as a valid, runtime-neutral OpenGAP agent named `ansible-manager`. Its sub-agents are `ansible-scout`, `ansible-specifier`, `ansible-implementer`, `ansible-cleaner`, `ansible-hardener`, `ansible-qa` and `ansible-architect`, plus `ansible-builder` under its original name. Five normalized skills and two runtime variants (Mistral Vibe, Antigravity CLI) come with it. Workflow shapes and schema requirements are validated against the official OpenGAP spec before orchestration logic is drafted.

- Shared understanding: [facts.md](facts.md) (25 accepted facts; metadata in `facts.meta.json`)
- Execution plan: [plan.md](plan.md) (approved, 11 steps)

## Done condition

All 25 facts in `facts.md` hold. Specifically:
- `opengap validate` passes for the root and all 8 sub-agents, and `opengap validate --compliance` passes.
- `python3 scripts/check_port.py all` passes.
- `opengap export --format system-prompt` succeeds.
- `~/.vibe` is unmodified.
- `MIGRATION.md` and `README.md` exist.
- The judgment-based facts (3, 9, 17, 20, 21, 23) are reviewed against the `MIGRATION.md` checklist.
