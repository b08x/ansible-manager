# Results: Ansible Manager Context Reduction (2026-12-08, release/0.1.0)

Baseline note: scratchpad `baseline-note.md`; exports in `/tmp/baseline_exports/` (pre) and `/tmp/final_exports/` (post). Baseline `git diff` saved at `/tmp/baseline_diff.txt`.

## Measured reduction (exported prompt words, `opengap export`)

| Export | Baseline | Final | Delta |
|--------|---------:|------:|------:|
| root system-prompt | 7015 | 4722 | -33% |
| root vibe | 9529 | 7245 | -24% |
| ansible-architect | 1287 | 1219 | -5% |
| ansible-builder | 1095 | 1037 | -5% |
| ansible-cleaner | 1118 | 1054 | -6% |
| ansible-hardener | 1050 | 992 | -6% |
| ansible-implementer | 1315 | 1106 | -16% |
| ansible-qa | 1060 | 1002 | -5% |
| ansible-scout | 1070 | 1070 | 0% |
| ansible-specifier | 941 | 942 | 0% |

Root reduction comes from: per-phase skill assignment (root `skills: []`), the patterns skill reshaped from a 580-line/18.9 KB body into a 2.2 KB index with the full catalog in `references/patterns.md` and the migration record in `references/migration.md`, and removal of the duplicated "Hard Rules" restatement from root `RULES.md`. Note: the `system-prompt` adapter embeds every real directory under an agent's `skills/`; phase agents reference their skills via `agents/<name>/skills/<name>` symlinks to the canonical `skills/` (validate resolves them; exporters skip symlinked dirs, so no duplicated bodies in exports).

## Fact verification

1. Selective skills + measured reduction — PASS (table above; skill bodies ≤ ~5 KB each, enforced by check_port).
2. Single concise policy source — PASS: root "Hard Rules" restatement removed; per-agent Task Card Protocol blocks replaced with a pointer to the canonical protocol in root `AGENTS.md`; SoD stays canonical in `agent.yaml` compliance with `DUTIES.md` as the readable view.
3. Phase-aware routing — PASS: `routing:` table in `workflows/ansible-manager-pipeline.yaml` (full + per-phase routes, builder cross-cutting); PROMPT.md decision order runs only the selected path; Cleaner and Hardener remain separate steps; check_port validates the DAG and routing presence.
4. Blocking approval gates — PASS: `specify` requires `steps.discovery_gate.outputs.discovery_approved == true`; `distill_cards` requires `steps.design_gate.outputs.design_approved == true`; false/missing/malformed approval stops the route (`on_approval_denied`); check_port rejects gate dependents whose conditions only test artifact presence.
5. Seven-pattern consistency — PASS: all active descriptions/duties/rules/workflows/README reference the seven essential patterns; model-routing metadata untouched and consistent across manifests, README matrix, and both runtime variants; check_port now fails on any active "15 pattern(s)" reference (historical mentions confined to MIGRATION.md, goals/, skill references/).
6. SoD/safety intact + all checks — PASS: `opengap validate` root + 8 sub-agents (0 errors), `opengap validate --compliance` (1 pre-existing warning: orchestrator role intentionally unassigned, documented in DUTIES.md), `python3 scripts/check_port.py all` (passed; vibe-baseline WARN is environmental — baseline file absent), exports succeed for system-prompt, vibe, and antigravity formats.

## Pre-existing work preserved

The uncommitted 7-pattern rewrite and model-routing edits were reconciled, not reset: model blocks intact in all 9 manifests, README routing matrix intact, and the 7-pattern simplification preserved as the new skill index + on-demand references. No commits made (explicit-request-only rule).
