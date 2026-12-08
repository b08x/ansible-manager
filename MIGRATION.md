# MIGRATION.md

Records the migration of the `ansible-lead` agent family from `~/.vibe` (Mistral Vibe) into this repository as the runtime-neutral OpenGAP agent **ansible-manager**. `~/.vibe` was treated as read-only source material; a checksum snapshot was taken before any porting work.

## Spec check

All file shapes and field families were checked against the official OpenGAP spec (Context7 library `/open-gitagent/opengap` — `spec/SPECIFICATION.md` and `docs.md` sources) **before** the workflow and manifest content was written. Source URLs recorded per family:

| Field family | Source (path in the opengap repo) | What was confirmed |
|---|---|---|
| Directory structure; required files | https://github.com/open-gitagent/opengap/blob/main/docs.md ("Directory Structure") | Only `agent.yaml` + `SOUL.md` are required; `RULES/PROMPT/AGENTS/DUTIES`, `skills/`, `tools/`, `workflows/`, `agents/`, `compliance/`, `config/`, `knowledge/`, `memory/`, `hooks/` are the optional standard slots |
| `agent.yaml` fields | …/spec/SPECIFICATION.md ("The Manifest > Optional Fields") | `extends`, `dependencies`, `skills` (kebab-case dir names), `tools` (file names **without extension**), `agents` (object keyed by agent name), `delegation.mode` (auto/explicit/router), `model.*`, `runtime.*`, `compliance.*`, `tags`, `metadata` (string/number/boolean values) |
| SoD config | …/spec/SPECIFICATION.md ("Segregation of duties") | shape: `roles[id,description,permissions]` (min 2), `conflicts` (pairs of defined role ids), `assignments` (agent→roles, assigned agents should exist in `agents`), `isolation.state/credentials`, `handoffs[action,required_roles(≥2),approval_required]`, `enforcement: strict|advisory`; validation rules section 18 item 8 |
| Workflow YAML (structured) | …/spec/SPECIFICATION.md ("10. Workflows > Structured Format (YAML)") | list-form `steps:` is the spec shape: each step is an object with `id`, free-text `action`, optional `depends_on`, `conditions`, `inputs`, `outputs`, and a runner (`agent:`/`skill:`/`tool:`); `${{ }}` interpolation; top-level `name`, `description`, `version`, `inputs`, optional `error_handling`. The map-form `steps:` shape from README's SkillsFlow example is an alternative; this port uses the SPECIFICATION.md list form |
| Workflow file extensions | …/docs.md ("workflows/ → Multi-step procedures/playbooks"); validated at write time | structured workflows are `.yaml`; narrative workflows are `.md` — both exist in the spec layout; `opengap validate` accepted both |
| Skill frontmatter | …/spec/SPECIFICATION.md ("7. Skills — Agent Skills Open Standard > SKILL.md Format") | required `name` (kebab-case ≤64) and `description` (≤1024); optional `license`, `compatibility`, `allowed-tools` (experimental), `metadata` (string-valued map); body guidance < ~5000 tokens (~20 KB) — this port is stricter (~5 KB) to keep SKILL.md a fast-loading register, moving catalogs to `references/` |
| Tool YAML | …/spec/SPECIFICATION.md ("8. Tools > Tool Schema") | `name`, `description`, `version`, `input_schema`, optional `output_schema`, optional `implementation` (script path/runtime/timeout — or an external endpoint/MCP server for MCP-backed tools), `annotations` (requires_confirmation, read_only, cost) |
| Knowledge index | …/docs.md | `index.yaml` with `documents: []` + `always_load` flags |

Runtime tool names (see "Tool-name verification" below) were confirmed against Context7 `/mistralai/mistral-vibe` and `/websites/antigravity_google_cli` before either variant config was written.

## Schema-conformance fixes (validation round, CLI 0.5.0)

The first `opengap validate` pass surfaced schema constraints the spec check had summarized loosely. Fixes applied, in `agent.yaml`, `agents/*/agent.yaml`, `tools/*.yaml`, and the goal tracker:

- **`supervision.review_cadence`** is an enum (`daily|weekly|monthly|quarterly|semi_annual|annual`) — `per_gate` became `daily` (closest cadence; the per-gate behavior stays in the workflows).
- **`supervision.escalation_triggers`** is a `oneOf` of single-key objects (`confidence_below`, `action_type`, `error_detected`, `data_classification_above`, `token_count_above`, `custom`) — the three context triggers became three `custom:` natural-language entries.
- **`communications.type`** enum — `reporting` became `correspondence`.
- **SoD `permissions`** are a closed enum (`create|submit|review|approve|reject|execute|audit|report`) — the role-specific free-form permissions were mapped onto it (see the DUTIES.md table) while role descriptions carry the nuance.
- **SoD `handoffs.required_roles`** needs ≥ 2 roles — the `commit` handoff (orchestrator-only by design) moved out of `agent.yaml` and stays as policy in RULES.md ("Git Discipline": orchestrator alone, only on explicit user request).
- **SoD `assignments`** are checked against the `agents:` section — the root agent's own orchestrator assignment lives in DUTIES.md policy instead of `agent.yaml`, leaving one benign validator note ("Role orchestrator is defined but not assigned to any agent"); the root manifest is not a member of its own `agents:` list.
- **Sub-agent manifests** lose the root-level `skills:`/`tools:` references (the validator resolves those paths inside each agent dir, which carries none) — delegated skill/tool names stay in each DUTIES.md and the phase descriptions; each sub-agent carries a minimal two-role SoD block (its own role + the conflicting role it must never hold).
- **Tool `implementation`** requires `type: mcp_server` + `url` (additional properties disallowed) — the MCP tool YAMLs use `type: mcp_server, url: stdio://<server>`.
- **Goal tracker rename:** the tracker directory carried the source family's original name in its path, `goalSlug` fields, and Q&A records; it was renamed to `goals/port-ansible-manager-to-opengap/` with slugs and prose updated so the old name appears repo-wide only in this file's map (`scripts/check_port.py names` enforces it).

## Old-to-new name map

| Old (Vibe) | New (OpenGAP) | Notes |
|---|---|---|
| `agents/ansible-lead.toml` | root `agent.yaml` + `SOUL.md`/`RULES.md`/`PROMPT.md`/`AGENTS.md` + `DUTIES.md` | orchestrator profile (destructive, per source) → orchestrator role |
| `agents/ansible-lead-scout.toml` | `agents/ansible-scout/` | |
| `agents/ansible-lead-specifier.toml` | `agents/ansible-specifier/` | |
| `agents/ansible-lead-implementer.toml` | `agents/ansible-implementer/` | |
| `agents/ansible-lead-cleaner.toml` | `agents/ansible-cleaner/` | |
| `agents/ansible-lead-hardener.toml` | `agents/ansible-hardener/` | |
| `agents/ansible-lead-qa.toml` | `agents/ansible-qa/` | |
| `agents/ansible-lead-architect.toml` | `agents/ansible-architect/` | |
| `agents/ansible-builder.toml` | `agents/ansible-builder/` | kept its original name |
| `prompts/ansible-lead.md` | root `SOUL.md`, `RULES.md`, `PROMPT.md`, `AGENTS.md`, `workflows/*` | section-by-section map below |
| `prompts/ansible-lead-{scout,specifier,implementer,cleaner,hardener,qa,architect}.md` | `agents/<new>/SOUL.md + RULES.md + DUTIES.md` | per-phase map below |
| `prompts/ansible-builder.md` | `agents/ansible-builder/SOUL.md + RULES.md + DUTIES.md` | |
| `skills/git-commit` | `skills/git-commit/` + `config/mistral-vibe.yaml` (variant defaults) | |
| `skills/sift-graph` | `skills/sift-graph/` (+ `references/`, `scripts/` sans `__pycache__`, `examples/`) | run artifacts (`output/`) not copied |
| `skills/ansible-patterns-anti-patterns` | `skills/ansible-patterns-anti-patterns/` + `references/patterns.md` | catalog moved out of SKILL.md |
| `skills/ist-gray-iac-ansible` | `skills/ist-gray-iac-ansible/` (+ `references/`, `scripts/`) | |
| `skills/ansible-builder` | `skills/ansible-builder/` | Vibe-only frontmatter keys moved to metadata + variant configs |
| Source skills not part of the family (typescript-lead, osbuild-*, etc.) | not ported | fact 25 |
| Section references: "Ansible Lead", "ansible-lead-*" spawn configs | `ansible-manager`, `ansible-<phase>` spawn configs | |

## Root prompt decomposition (section → file)

Source: `~/.vibe/prompts/ansible-lead.md` (26 KB).

| § Source section | New location |
|---|---|
| Role ("orchestrator, not an implementer") | `SOUL.md` (Core Identity) + `RULES.md` (Must Always 1) |
| Project Discovery (Phase 0) | `workflows/discovery-gate.md` + `SOUL.md` values |
| Skills (project skill loading) | `RULES.md` Must Always 2 + `AGENTS.md` Capabilities + `workflows/discovery-gate.md` |
| The Pipeline (phases 0–6 + builder) | `workflows/ansible-manager-pipeline.yaml` (steps/gates) + `SOUL.md` pipeline nucleus; per-phase detail stays in each sub-agent's RULES.md |
| Kanban Distillation (trackboi board rules) | root `RULES.md` (card lifecycle, solo board writer, blockers, move-on-verified-evidence) + `tools/trackboi.yaml` + `workflows/ansible-manager-pipeline.yaml` (distill_cards, error_handling) |
| How to Orchestrate / Delegation Pattern | `AGENTS.md` (spawn protocol, fallback) + `PROMPT.md` (standing framing) + `workflows/*` |
| Handling Failures | `workflows/ansible-manager-pipeline.yaml` `error_handling` + `SOUL.md` values + `RULES.md` (re-delegation-once rule) |
| Hard Rules (9 items) | `RULES.md` (Must Always / Must Never; all 9 restated and distributed) |
| Git Repository Tasks | `RULES.md` ("Git Discipline") — never auto-commit, atomic commits, conventional format, branch conventions, pre-commit workflow, pipeline git table |
| Reporting (6-point format) | `PROMPT.md` ("Reporting Format") |
| Example Workflow | `workflows/ansible-manager-pipeline.yaml` (the pipeline as executable steps; the tailscale example was kept as the workflow's narrative in discovery-gate.md's rationale) — runtime-neutral version; runtime-specific spawn signatures live in `config/mistral-vibe.yaml` |
| Ansible MCP Tools (usage discipline) | `tools/ansible.yaml` + per-agent tool notes in `agent.yaml`/`agents/*/agent.yaml` + QA/Implementer/Architect RULES.md |

Trim rule applied: only duplicated prose, runtime-specific tool chatter (e.g. the Mistral Vibe commit footer, "Generated by Mistral Vibe"), and stale examples were dropped; every rule, gate, and contract was moved. The example workflow (tailscale walkthrough) was deliberately not carried as literal prose because the pipeline YAML is the executable equivalent; the walkthrough-style spawn examples now live as the `subagent_spawn.message_protocol` entries.

## Per-phase prompt decomposition

For each phase, each source `##` section maps as: **Role → SOUL.md**; **Project Context → SOUL.md / RULES.md Must Always**; **Hard Rules / 15 Patterns / What You Do(NOT) Do / Gate Criteria / Output Format → RULES.md**; **Task Card Protocol (Trackboi) → DUTIES.md "Task Card Protocol"**; **Ansible MCP Tools → RULES.md tool bullet + agent.yaml `tools:`**.

Old sub-agent → new role mapping (and safety, per source TOMLs):

| Sub-agent | Old tools ch |
|---|---|
| ansible-scout | checker·neutral |
| ansible-specifier | maker·neutral |
| ansible-implementer | maker·destructive |
| ansible-cleaner | maker·destructive |
| ansible-hardener | maker·destructive |
| ansible-qa | checker·neutral |
| ansible-architect | auditor·neutral |
| ansible-builder | executor·destructive |

`agent.yaml` `compliance.segregation_of_duties.roles` = {orchestrator, maker, checker, auditor, executor}; conflicts and assignments mirror DUTIES.md. Contents of each prompt were carried over: methodology ordering, thresholds, gate checklists, report shapes — see each sub-agent's RULES.md for the specifics.

## Skill normalization

Vibe-only frontmatter keys (`user-invocable`, `allowed-tools`, `compatibility: Mistral Vibe 3.0+`) were removed from the runtime-neutral `SKILL.md` files. Where the key carried behaviorally relevant data it was preserved:

- `user-invocable: true` → recorded in each skill's `metadata.variant_defaults` (or noted) for the Mistral Vibe variant config to consume.
- `allowed-tools: bash read_file write_file edit grep` (ansible-builder) → `metadata.variant_defaults` note; the runtime-neutral core relies on the orchestrator's capability map (`config/*.yaml`).
- `compatibility: "Mistral Vibe 3.0+"` → `config/mistral-vibe.yaml` (`version: 3.0+`).
- `argument-hint` (sift-graph) → command-line hint kept in the SKILL.md query examples.

- **Trimmed prose:** the sift-graph provenance/metadata detail stays in `references/provenance-examples.md` + `references/rubric.yaml`; the ansible-patterns full catalog lives in `references/patterns.md`; the ist-gray-iac corpus stays in its references/ and scripts/ trees. `sift-graph/output/` (run artifacts) was **not** copied. `sift-graph/scripts/__pycache__/` was **not** copied.

## Tool-name verification

Verified lists recorded before the variant configs were written:

- **Mistral Vibe** (Context7 `/mistralai/mistral-vibe` — README "Features/Tool Configuration", builtins `vibe/plugins/builtins/vibe/skills/vibe/SKILL.md`): built-in tool names used here and confirmed in docs: `read_file`, `write_file`, `edit`, `bash` (+ `process_start` for background launches, not needed mid-pipeline), `todo`, `ask_user_question`, `agents.spawn` (qualified `agents_spawn`), `skill`. Docs note: there is **no `grep` tool** (searching is via the shell: `rg`/`grep` commands) and **no `task` tool** (subagents via `agents.spawn`). MCP tools pattern: `mcp_{server}.{tool}` / wildcards like `codebase_memory_mcp_*`. Per-tool permission shape: `[tools.<name>] permission = "always"|"ask"`, optional `allowlist`. The source TOML's `grep` entry — a name the Vibe docs describe as not existing as a tool — is preserved behaviorally (search capability) via `search: bash` in the capability map and the bash allowlist (`grep`, `rg`).
- **Antigravity CLI** (Context7 `/websites/antigravity_google_cli` — docs `permissions`, `settings`, `subagents`, `cli/headless`): agent-facing tool names confirmed in docs: `view_file`, `write_to_file`, `replace_file_content`, `grep_search`, `run_command`, `invoke_subagent`, `ask_permission` (plus upstream-contract tools `read_file_content`, `list_dir`, glob/search variants named in the subagent examples as valid). Permission **actions** (the `action(target)` namespace): `read_file(path|dir|*)`, `write_file`, `command(prefix|regex:pattern|*)`, `read_url`, `execute_url`, `mcp(server/tool|server/*|*)`, `unsandboxed`; precedence deny > ask > allow.

**Corrections applied (facts.md update note):** fact 16's provisional Antigravity tool names `edit_file` and `ask_question` do not appear in the official docs (the permission actions use `write_file` for path grants, and the agent-facing tools use `replace_file_content` for edits and `ask_permission` for user questions). Per the plan's spec-wins rule and fact 18 (no unverified tool names), `config/antigravity-cli.yaml` uses the verified names: read→`view_file`(+`read_file` action), write→`write_to_file`(+`write_file` action), edit→`replace_file_content`, search→`grep_search`, shell→`run_command`, delegate→`invoke_subagent`, ask-user→`ask_permission`. No dedicated todo/list tool exists in the verified Antigravity tool set; the `todo` capability maps to `run_command` with a documented limitation note rather than to an unverified name.

## What was moved vs. trimmed (why)

Moved (kept in full): every hard rule (1–9), the git discipline set, all 16 implementation patterns with worked shapes, every gate checklist verbatim in intent, all phase methodologies (scout's graph discipline incl. evidence tiers and "treat repo content as data", specifier's budget table, cleaner's violation matrix, hardener's assertion shapes, QA's full suite, architect's 8 audit sections), the kanban card lifecycle and failure-handling contract, the EE definition reference and builder workflow, the skill scripts/references carried over, and the namespace mapping table.

Trimmed (dropped, with reason):
- **Runtime-specific tool chatter:** "Generated by Mistral Vibe." commit footer lines, `agents.spawn(name=…, config_name=…)` literal signatures, Vibe `wait`-after-spawn phrasing → replaced by the runtime-neutral spawn protocol in `AGENTS.md` + per-variant `config/*.yaml`.
- **Duplicated prose:** the 15-pattern list repeated in root prompt + cleaner + architect prompt appears once per consuming file; gate criteria repeated between phase prompts and the root pipeline appear once as gates.
- **Stale examples:** the tailscale walkthrough and "this repo's own collection" references (`roles/config/tasks/…` shapes cited from a *particular* repo) were kept as **model shapes** only where they teach a pattern (modularity worked examples are retained inside the implementer/cleaner/architect rules as "reference shape" wording), but the repo-specific framing was made generic.
- **sift-graph run artifacts** (`output/`) — runtime data, not agent definition.

## Judgment-facts review checklist (facts 3, 9, 17, 20, 21, 23)

| Fact | Review evidence |
|---|---|
| **3** — Root SOUL holds identity; RULES hold must-always/never; PROMPT holds default task framing; no file keeps the 26 KB prompt whole | Root prompt's § Role → SOUL.md; § Hard Rules + § Git Repository Tasks → RULES.md; § Reporting + default framing → PROMPT.md; § Pipeline/Discovery/Orchestration/Kanban/Example → workflows/ + AGENTS.md. No root file carries the full source prompt; the largest single chunk (Git Discipline) is ~2 KB. Verified by section-map above and by the source→port heading diffusion. |
| **9** — workflows/ structured YAML in SPECIFICATION.md list-form (`id`, `action`, `depends_on`, `conditions`) covering Scout→…→Architect + narrative .md for the discovery gate | `workflows/ansible-manager-pipeline.yaml` steps list-form, all four fields present, `agent:` runner per step, gates as conditional manager steps, error_handling block; `workflows/discovery-gate.md` narrative. Written **after** the spec check above; `opengap validate` accepts it. |
| **17** — mistral-vibe.yaml maps all 8 abstract capabilities with Vibe names + per-tool permissions | `config/mistral-vibe.yaml` `capabilities:` covers read/write/edit/search/shell/delegate/ask-user/todo; `per_tool_permissions` with `permission` and `allowlist` entries; names per Tool-name verification. |
| **20** — every capability an agent or skill depends on has a mapping in both variant configs | The 8 capabilities are the closed set used by SOUL/RULES/workflows (file read/write/edit, search, check-mode shell, delegation, user questions, task tracking). Both variant configs define all 8. Scripted check: `python3 scripts/check_port.py variants` asserts closure against `config/default.yaml`. |
| **21** — every behavioral rule, phase gate and handoff contract appears in the port | Partial proxies: (a) the section maps in this file account for every root-prompt section; (b) gate criteria present in each sub-agent's RULES.md match the source gate bullets (offset preserved); (c) the kanban contract (solo board writer, verify-before-move, blocker pause, evidence-or-nothing, one re-delegation, stop-at-user) is restated in root RULES.md and DUTIES.md; (d) `scripts/check_port.py docs` asserts MIGRATION covers every source agent/prompt/skill. Trims limited to the three categories above. |
| **23** — MIGRATION.md records old→new mapping of every agent, prompt, skill + what was moved/trimmed and why | This file: name map (9 agent rows + 9 prompt rows + 5 skill rows), decomposition tables, moved-vs-trimmed list with justification, spec check with source URLs, tool-name verification with corrections. |

## Port inventory (what exists now)

- Root: `agent.yaml`, `SOUL.md`, `RULES.md`, `PROMPT.md`, `AGENTS.md`, `DUTIES.md`, `README.md`, `MIGRATION.md`
- Sub-agents (8): `agents/{ansible-scout,ansible-specifier,ansible-implementer,ansible-cleaner,ansible-hardener,ansible-qa,ansible-architect,ansible-builder}/{agent.yaml,SOUL.md,RULES.md,DUTIES.md}`
- Skills (5): `skills/{git-commit,sift-graph,ansible-patterns-anti-patterns,ist-gray-iac-ansible,ansible-builder}/SKILL.md` + carried `references/`/`scripts/`/`examples/`
- Tools (5): `tools/{codebase-memory,context7,deepwiki,ansible,trackboi}.yaml`
- Configs: `config/{default,mistral-vibe,antigravity-cli}.yaml`
- Workflows (2): `workflows/{ansible-manager-pipeline.yaml,discovery-gate.md}`
- Scripted check: `scripts/check_port.py`
- Knowledge/memory/compliance/hooks: minimal ansible-manager-appropriate content; template placeholders replaced
