# ansible-manager

A runtime-neutral [OpenGAP](https://github.com/open-gitagent/opengap) (Git Agent Protocol) agent definition that orchestrates **any Ansible control repository** through a discovery-gated six-phase pipeline. Ported from the family's Mistral Vibe form recorded in [MIGRATION.md](MIGRATION.md)'s old→new map.

```
You delegate. The phases verify. Commits wait for you.
```

## Layout

```
agent.yaml            Manifest — name, skills, tools, delegation, compliance (SoD, supervision)
SOUL.md               Identity: orchestrator-not-implementer, evidence-first, terse
RULES.md              Hard constraints: 9 rules, host-testing boundary, git discipline
PROMPT.md             Default task framing and the 6-point reporting format
AGENTS.md             Framework-agnostic summary for tooling + spawn/fallback protocol
DUTIES.md             Segregation-of-duties policy: roles, conflict matrix, handoffs
workflows/            ansible-manager-pipeline.yaml (structured steps)
                      discovery-gate.md (narrative phase-0 gate)
agents/               8 sub-agents: ansible-{scout,specifier,implementer,cleaner,
                      hardener,qa,architect} + ansible-builder (all with agent.yaml,
                      SOUL.md, RULES.md, DUTIES.md)
skills/               5 runtime-neutral skills: git-commit, sift-graph,
                      ansible-patterns-anti-patterns, ist-gray-iac-ansible, ansible-builder
tools/                5 MCP-compatible tool definitions: codebase-memory, context7,
                      deepwiki, ansible (ansible-dev-tools), trackboi (kanban board)
config/               default.yaml (neutral) + mistral-vibe.yaml + antigravity-cli.yaml
knowledge, memory,    Minimal, ansible-manager-appropriate content
compliance, hooks
scripts/check_port.py  Port-integrity + lint checks (python3 scripts/check_port.py --help)
MIGRATION.md          Old→new mapping, spec check, trim log
```

## The pipeline

Every change flows through discovery plus six gated phases; the orchestrator delegates **all** phase work:

| Phase | Sub-agent | Does | Gate |
|-------|-----------|------|------|
| 0 | `ansible-scout` | Inventories the project, authors the project-conventions skill | Skill exists, reflects the repo, human reviewed |
| 1 | `ansible-specifier` | Designs roles/playbooks: variable schema, tags, Gherkin criteria, task breakdown | Human approves design |
| 2 | `ansible-implementer` | Writes production code per the 15 patterns | `--syntax-check`, `--tags assert --check`, `ansible-lint` pass |
| 3 | `ansible-cleaner` | Refactors to patterns and modularity budgets, zero behavior change | Zero new violations; check mode still passes |
| 4 | `ansible-hardener` | Adds `tasks/assert.yml`, idempotency force-overrides, layer-boundary checks | `--tags assert --check` passes |
| 5 | `ansible-qa` | Runs the full suite from the project skill (lint, syntax, `--check --diff`, molecule, pre-commit, budgets) | All applicable checks pass |
| 6 | `ansible-architect` | Audits patterns, scoping, dependency direction, blast radius; updates tracking docs | Zero violations; impact documented |

Cross-cutting: `ansible-builder` handles execution-environment work (EE definitions, `ansible-builder create/build`, image verification) whenever it arises.

Work is tracked on a trackboi kanban board whose columns mirror the pipeline. The orchestrator is the sole board writer: sub-agents report evidence in their replies, the orchestrator reproduces the gate command, and only then does a card move. Blockers pause every downstream card. An unreproducible sub-agent claim is a gate failure — one evidence-or-nothing re-delegation, then it goes to the user.

## Using a runtime variant

The core is runtime-neutral. Runtimes map the abstract capabilities (read, write, edit, search, shell, delegate, ask-user, todo) to native tools:

- **Mistral Vibe** — `config/mistral-vibe.yaml`: capability → tool map (`read_file`, `write_file`, `edit`, `bash`, `agents.spawn`, `todo`, `ask_user_question`), `enabled_tools`, per-tool `permission`/`allowlist`, and the spawn protocol. Vibe-only skill frontmatter keys (`user-invocable`, `allowed-tools`, `compatibility`) live here, not in the neutral `SKILL.md` files.
- **Antigravity CLI** — `config/antigravity-cli.yaml`: capability → tool map (`view_file`, `replace_file_content`, `grep_search`, `run_command`, `invoke_subagent`, `ask_permission`, `write_to_file`) plus `permissions.allow/ask/deny` rules in the CLI's `action(target)` syntax (deny > ask > allow).
- `config/default.yaml` names the abstract capability set both variants must cover.

To run under a different host: point the host at this repository's root; `opengap export --format system-prompt` produces the root identity+rules prompt, sub-agent prompt files are per-`agents/<name>/`, and skills/tools/configs translate per the variant config.

## Validation

```bash
opengap validate                     # root manifest
opengap validate -d agents/ansible-scout    # repeat for each of the 8 sub-agents
opengap validate --compliance        # compliance + segregation-of-duties checks
python3 scripts/check_port.py all    # port-integrity facts: names, skills, agents, workflows, variants, docs, vibe-intactness
opengap export --format system-prompt   # exports the root prompt
```

## Boundaries worth knowing

- **Never auto-commit.** Diffs are shown; `git add`/`git commit` happen only when you explicitly request.
- **Check-mode by default.** No mutating playbook runs against the host; such testing belongs in a dev container or an agreed remote target.
- **Project skill outranks defaults.** The Scout authors a per-project conventions skill at runtime; nothing project-specific is hardcoded here.
- Non-ansible agents from the source setup (e.g. typescript-lead, osbuild-*) were deliberately not ported.
