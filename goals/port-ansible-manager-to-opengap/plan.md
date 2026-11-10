# Plan: Port the Mistral Vibe agent family (old→new map in MIGRATION.md) to OpenGAP as `ansible-manager`

## Solution approach

Build the OpenGAP agent in the repo root. `~/.vibe` stays read-only. Prompts are decomposed by role, not copied. The core is runtime-neutral, with `config/mistral-vibe.yaml` and `config/antigravity-cli.yaml` mapping capabilities to native tools. Validation is done with the installed `opengap` CLI (`validate`, `export`) and one scripted lint, `scripts/check_port.py`, that covers the facts `opengap` does not check. The spec (SPECIFICATION.md, via Context7 `/open-gitagent/opengap`) is the authority for file shapes. README's SkillsFlow variant is not used.

Baseline: `opengap validate` currently passes on the template scaffold, which contains `example-skill`, placeholder SOUL/DUTIES, `compliance/`, `config/default.yaml`, `hooks/` and `knowledge/index.yaml`.

Source map (read-only):
- `~/.vibe/agents/<family>*.toml` (8) — family name recorded in MIGRATION.md and `ansible-builder.toml`
- `~/.vibe/prompts/<family>*.md` — family name recorded in MIGRATION.md (26 KB root, 5-10 KB per phase) and `ansible-builder.md`
- Skills: `git-commit`, `sift-graph`, `ansible-patterns-anti-patterns`, `ist-gray-iac-ansible`, `ansible-builder`
- The root prompt's sections: Role, Project Discovery, Skills, The Pipeline, Kanban Distillation, How to Orchestrate, Hard Rules, Git Repository Tasks, Reporting, Example Workflow, Ansible MCP Tools

Name map: the old family name (MIGRATION.md's old→new map) → `ansible-manager`. Sub-agents: `<old-family>-<phase>` → `ansible-<phase>` for scout, specifier, implementer, cleaner, hardener, qa and architect. `ansible-builder` keeps its name.

## Ordered steps

1. **Spec check (facts 9, 17).**
   - Re-query Context7 `/open-gitagent/opengap` for workflow YAML fields, `agent.yaml` fields (`skills`, `tools`, `delegation`, `agents`, `compliance.segregation_of_duties`), skill frontmatter, and `config/<env>.yaml` semantics.
   - Re-confirm the Vibe tool names (`/mistralai/mistral-vibe`) and the Antigravity CLI tool names and permission syntax (`/websites/antigravity_google_cli`).
   - Record the findings in a "Spec check" section of `MIGRATION.md`.
   - Touches: `MIGRATION.md`.
   - Verify: the section cites a source URL for each field family. The scripted check in step 11 asserts every workflow key appears in that section.
2. **Skill audit and normalization (facts 10-14).**
   - Create `skills/<name>/SKILL.md` for the five skills.
   - Keep `name`, `description`, `license` and `metadata`. Remove `user-invocable`, `allowed-tools` and `compatibility: Mistral Vibe 3.0+` from the neutral frontmatter. Move their data into `metadata` and the variant configs.
   - Trim each body to about 5 KB or less. Move the `sift-graph` and `ansible-patterns-anti-patterns` catalogs to `references/`.
   - Copy `ist-gray-iac-ansible/{references,scripts}` and `sift-graph/{references,scripts,examples}`. Skip `sift-graph/output/`. Fix relative paths.
   - Delete `skills/example-skill`.
   - Verify: `opengap validate` (skills section). `scripts/check_port.py skills` checks name equals directory, SKILL.md body is at most about 5 KB, no `output/` directory exists, and every referenced relative path exists.
3. **Root identity and rules (facts 2, 3, 20, 21).**
   - Split the root family prompt (26 KB, name in MIGRATION.md) into `SOUL.md` (Role, voice), `RULES.md` (Hard Rules, host-testing boundary, destructive-safety), `PROMPT.md` (Reporting, default framing), `AGENTS.md` (framework-agnostic fallback and delegation guidance), and `workflows/` (Pipeline, Discovery, Orchestration, Kanban Distillation, Git tasks, Example).
   - Touches: `SOUL.md`, `RULES.md`, `PROMPT.md`, `AGENTS.md`, and `agent.yaml` (name, description, skills, delegation, `agents:` list, model and runtime fields mapped from the TOML).
   - Verify: `opengap validate`, and a checklist in `MIGRATION.md` mapping each source `##` section to its new file.
4. **Phase sub-agents and builder (facts 4, 5, 7).**
   - For each of 8 agents, create `agents/<name>/{agent.yaml,SOUL.md,RULES.md,DUTIES.md}` from its prompt and TOML.
   - Per-agent skill lists come from `enabled_skills`.
   - Roles: scout, qa and architect are checker or auditor; specifier is maker; implementer, cleaner and hardener are maker; builder is executor. Safety follows the source TOML: `destructive` for cleaner, hardener and implementer, `neutral` for the rest.
   - Verify: `opengap validate -d agents/<name>` for each of the 8, plus `check_port.py agents`.
5. **Segregation of duties (fact 7).** Fill root `DUTIES.md` and `agent.yaml` `compliance.segregation_of_duties` (roles, conflicts, assignments, handoffs, enforcement). Verify: `opengap validate --compliance`.
6. **Workflows (facts 8, 9).**
   - Write `workflows/ansible-manager-pipeline.yaml` in list-form `steps` with `id`, `action`, `depends_on`, `conditions`, covering Scout through Architect and the gates from the source prompt.
   - Write `workflows/discovery-gate.md` as a narrative workflow.
   - Verify: `opengap validate`, and `check_port.py workflows` parses the YAML, checks the step ids and `depends_on` graph is acyclic and complete, and checks that file extensions are `.yaml` or `.md`.
7. **Tools and variants (facts 15-19).**
   - Write `tools/{codebase-memory,context7,deepwiki,ansible,trackboi}.yaml` as MCP-compatible definitions.
   - Define the abstract capabilities (read, write, edit, search, shell, delegate, ask-user, todo) once.
   - Write `config/mistral-vibe.yaml` and `config/antigravity-cli.yaml` with the tool-name map and permissions: Vibe `enabled_tools` and per-tool `permission`/allowlist, Antigravity `permissions.allow/ask/deny` in `action(target)` form.
   - Keep `config/default.yaml` as the runtime-neutral defaults.
   - Verify: `check_port.py variants` asserts each capability used by any agent or skill resolves in both variants, and that tool names come from a verified list recorded in `MIGRATION.md`.
8. **Template cleanup (fact 2).**
   - Replace the placeholder `knowledge/index.yaml`, `compliance/*`, `hooks/*` and `README.md` with ansible-manager content, or minimal valid stubs.
   - Do not add hooks or knowledge that the source does not imply.
   - Verify: `grep` finds no `my-agent`, `[your domain]` or `(define` placeholder text.
9. **Rename sweep (fact 6).** Replace stray old-family-name references everywhere. Verify: `check_port.py names` finds no old-family name in any path or file content in the repo, except inside the old-to-new map in `MIGRATION.md`.
10. **Docs (facts 22, 23).** Write `MIGRATION.md` (agent, prompt and skill mapping, trim log, spec check) and `README.md` (layout, pipeline, variant usage). Verify: `check_port.py docs` checks every source agent, prompt and skill name appears in the `MIGRATION.md` map.
11. **Scripted check and full gate (facts 1, 24, 25).**
    - Write `scripts/check_port.py` (stdlib only, run with `python3`) covering facts 4-8, 10-14, 18, 22 and 25.
    - Run, in this order: `opengap validate` (root and all 8 sub-agents), `opengap validate --compliance`, `python3 scripts/check_port.py all`, `opengap export --format system-prompt` (exit 0 and output contains `ansible-manager` and RULES text), and a check that `~/.vibe` is unchanged (stat/checksum snapshot taken before step 2) and that no `.bak` or `~` files or non-ansible agents were ported.
    - Fix and re-run until all pass.

## Fact → verification coverage

| Facts | Check |
|---|---|
| 1, 24 | `opengap validate`; `opengap export --format system-prompt` |
| 2, 6 | `check_port.py names` and placeholder grep |
| 4, 5, 7 | `opengap validate -d agents/*`; `check_port.py agents` |
| 8 | `check_port.py workflows` |
| 10-14 | `check_port.py skills` |
| 15, 16, 18, 19 | `check_port.py variants` and tool file existence |
| 22 | `check_port.py docs` |
| 25 | `~/.vibe` checksum compare; `check_port.py names` |
| 3, 9, 17, 20, 21, 23 | Manual review (no automated check): section-to-file checklist in `MIGRATION.md`, spec-check section, README read-through |

## Risks and open questions

- **Spec versus runtime gaps:** `opengap validate` only checks structure. It cannot prove the variant configs are accepted by Vibe or Antigravity CLI. Their tool names rest on Context7 docs, and I'll flag anything I can't confirm rather than guess.
- **Facts 3, 9, 17, 20, 21 and 23 are judgment-based:** they have no automated check, so I'll rely on the `MIGRATION.md` checklist. Fact 21 (no rule lost) is the hardest to prove. I'll diff section headings and gate phrases between source and port as a partial proxy.
- **Trimming risk:** the 26 KB root prompt has overlapping sections. Trimming is limited to duplicated prose, tool chatter and stale examples. Anything unclear is moved, not dropped.
- **`opengap` version differences:** CLI 0.5.0 may differ from the spec on some fields. If so, the spec wins and I'll note the CLI behaviour.
- **Project-skill concept:** the Scout writes a per-project skill at run time. The port must keep that behaviour without hardcoding any project skill.
- **Testing boundary:** nothing here runs Ansible against the host. The port only edits files and runs validators. Any later playbook testing of the agent must go through a dev container.
