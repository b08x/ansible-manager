This page provides a **comprehensive reference** for the migration of the `ansible-lead` agent family from Mistral Vibe to the runtime-neutral OpenGAP agent **ansible-manager**. It documents the **old-to-new name mapping** for all components (agents, prompts, skills, tools) and the **port inventory** of what exists in the repository after migration. This ensures traceability, compliance with OpenGAP specifications, and clarity for developers working with the new structure.

---

## Old-to-New Name Mapping

The migration involved a systematic renaming and restructuring of all components to align with OpenGAP conventions. The mapping below covers **agents**, **prompts**, **skills**, and **tools**.

### Agent and Prompt Mapping

| **Old (Mistral Vibe)** | **New (OpenGAP)** | **Notes** |
|------------------------|-------------------|-----------|
| `agents/ansible-lead.toml` | Root `agent.yaml` + `SOUL.md`/`RULES.md`/`PROMPT.md`/`AGENTS.md` + `DUTIES.md` | Orchestrator profile (destructive in source) → orchestrator role in OpenGAP. |
| `agents/ansible-lead-scout.toml` | `agents/ansible-scout/` | Scout agent for project discovery and convention capture. |
| `agents/ansible-lead-specifier.toml` | `agents/ansible-specifier/` | Specifier agent for design and task breakdown. |
| `agents/ansible-lead-implementer.toml` | `agents/ansible-implementer/` | Implementer agent for writing Ansible code. |
| `agents/ansible-lead-cleaner.toml` | `agents/ansible-cleaner/` | Cleaner agent for refactoring against patterns. |
| `agents/ansible-lead-hardener.toml` | `agents/ansible-hardener/` | Hardener agent for security and compliance checks. |
| `agents/ansible-lead-qa.toml` | `agents/ansible-qa/` | QA agent for verification and testing. |
| `agents/ansible-lead-architect.toml` | `agents/ansible-architect/` | Architect agent for auditing and governance. |
| `agents/ansible-builder.toml` | `agents/ansible-builder/` | Retained original name; executor role for EE builds. |
| `prompts/ansible-lead.md` | Root `SOUL.md`, `RULES.md`, `PROMPT.md`, `AGENTS.md`, `workflows/*` | Root prompt decomposed into modular files. |
| `prompts/ansible-lead-{scout,specifier,implementer,cleaner,hardener,qa,architect}.md` | `agents/<new>/SOUL.md + RULES.md + DUTIES.md` | Per-phase prompts decomposed into agent-specific files. |
| `prompts/ansible-builder.md` | `agents/ansible-builder/SOUL.md + RULES.md + DUTIES.md` | Builder prompt decomposed into agent files. |

Sources: [MIGRATION.md](MIGRATION.md#L50-L80)

---

### Skill Mapping

| **Old (Mistral Vibe)** | **New (OpenGAP)** | **Notes** |
|------------------------|-------------------|-----------|
| `skills/git-commit` | `skills/git-commit/` + `config/mistral-vibe.yaml` (variant defaults) | Runtime-neutral SKILL.md with variant-specific configs. |
| `skills/sift-graph` | `skills/sift-graph/` (+ `references/`, `scripts/` sans `__pycache__`, `examples/`) | Run artifacts (`output/`) excluded. |
| `skills/ansible-patterns-anti-patterns` | `skills/ansible-patterns-anti-patterns/` + `references/patterns.md` | Catalog moved out of SKILL.md. |
| `skills/ist-gray-iac-ansible` | `skills/ist-gray-iac-ansible/` (+ `references/`, `scripts/`) | Full directory structure preserved. |
| `skills/ansible-builder` | `skills/ansible-builder/` | Vibe-only frontmatter keys moved to metadata. |

Sources: [MIGRATION.md](MIGRATION.md#L82-L90)

---
### Tool Mapping

The migration also involved mapping **abstract capabilities** to **runtime-specific tool names** for Mistral Vibe and Antigravity CLI. The abstract capabilities are defined in [`config/default.yaml`](config/default.yaml#L10-L20) and mapped in the variant configs:

| **Abstract Capability** | **Mistral Vibe Tool** | **Antigravity CLI Tool** |
|-------------------------|-----------------------|---------------------------|
| `read` | `read_file` | `view_file` |
| `write` | `write_file` | `write_to_file` |
| `edit` | `edit` | `replace_file_content` |
| `search` | `bash` (via `rg`/`grep`) | `grep_search` |
| `shell` | `bash` | `run_command` |
| `delegate` | `agents.spawn` | `invoke_subagent` |
| `ask-user` | `ask_user_question` | `ask_permission` |
| `todo` | `todo` | `run_command` |

Sources:
- [config/default.yaml](config/default.yaml#L10-L20)
- [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L10-L20)
- [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L10-L20)

---
### Role and Safety Mapping

The **old sub-agent safety classifications** (from Mistral Vibe TOMLs) were mapped to OpenGAP **roles** and **permissions** in [`agent.yaml`](agent.yaml#L90-L140):

| **Sub-Agent** | **Old Safety Classification** | **New Role** | **Permissions** |
|---------------|-------------------------------|--------------|-----------------|
| `ansible-scout` | checker·neutral | checker | `review`, `audit`, `execute`, `report` |
| `ansible-specifier` | maker·neutral | maker | `create`, `submit`, `execute` |
| `ansible-implementer` | maker·destructive | maker | `create`, `submit`, `execute` |
| `ansible-cleaner` | maker·destructive | maker | `create`, `submit`, `execute` |
| `ansible-hardener` | maker·destructive | maker | `create`, `submit`, `execute` |
| `ansible-qa` | checker·neutral | checker | `review`, `audit`, `execute`, `report` |
| `ansible-architect` | auditor·neutral | auditor | `audit`, `report`, `approve` |
| `ansible-builder` | executor·destructive | executor | `create`, `execute`, `submit` |

Sources:
- [MIGRATION.md](MIGRATION.md#L100-L110)
- [agent.yaml](agent.yaml#L90-L140)

---

## Port Inventory

The **port inventory** lists all components that exist in the repository after migration. This section provides a **complete snapshot** of the current state, organized by category.

---

### Root Files
The root directory contains the following files, which define the **orchestrator** and its core behavior:

| **File** | **Purpose** |
|----------|-------------|
| `agent.yaml` | Root manifest for `ansible-manager` (orchestrator). |
| `SOUL.md` | Core identity, values, and methodology. |
| `RULES.md` | Hard rules, git discipline, and must-always/must-never constraints. |
| `PROMPT.md` | Default task framing and reporting format. |
| `AGENTS.md` | Spawn protocol, delegation pattern, and fallback rules. |
| `DUTIES.md` | Task card protocol, phase responsibilities, and handoffs. |
| `README.md` | Overview of the pipeline, layout, and variants. |
| `MIGRATION.md` | This file: old-to-new mapping and port inventory. |
| `CHANGELOG.md` | Change history and version notes. |

Sources: [MIGRATION.md](MIGRATION.md#L180-L190)

---

### Sub-Agents
There are **8 sub-agents**, each with a dedicated directory containing the following files:

| **Agent** | **Directory** | **Files** |
|-----------|---------------|-----------|
| Scout | `agents/ansible-scout/` | `agent.yaml`, `SOUL.md`, `RULES.md`, `DUTIES.md` |
| Specifier | `agents/ansible-specifier/` | `agent.yaml`, `SOUL.md`, `RULES.md`, `DUTIES.md` |
| Implementer | `agents/ansible-implementer/` | `agent.yaml`, `SOUL.md`, `RULES.md`, `DUTIES.md` |
| Cleaner | `agents/ansible-cleaner/` | `agent.yaml`, `SOUL.md`, `RULES.md`, `DUTIES.md` |
| Hardener | `agents/ansible-hardener/` | `agent.yaml`, `SOUL.md`, `RULES.md`, `DUTIES.md` |
| QA | `agents/ansible-qa/` | `agent.yaml`, `SOUL.md`, `RULES.md`, `DUTIES.md` |
| Architect | `agents/ansible-architect/` | `agent.yaml`, `SOUL.md`, `RULES.md`, `DUTIES.md` |
| Builder | `agents/ansible-builder/` | `agent.yaml`, `SOUL.md`, `RULES.md`, `DUTIES.md` |

Sources:
- [MIGRATION.md](MIGRATION.md#L180-L190)
- [scripts/check_port.py](scripts/check_port.py#L20-L30)

---
### Skills
There are **5 skills**, each with a `SKILL.md` file and additional directories for references, scripts, or examples:

| **Skill** | **Directory** | **Contents** |
|-----------|---------------|--------------|
| git-commit | `skills/git-commit/` | `SKILL.md` |
| sift-graph | `skills/sift-graph/` | `SKILL.md`, `references/`, `scripts/`, `examples/` |
| ansible-patterns-anti-patterns | `skills/ansible-patterns-anti-patterns/` | `SKILL.md`, `references/patterns.md` |
| ist-gray-iac-ansible | `skills/ist-gray-iac-ansible/` | `SKILL.md`, `references/`, `scripts/` |
| ansible-builder | `skills/ansible-builder/` | `SKILL.md` |

Sources:
- [MIGRATION.md](MIGRATION.md#L180-L190)
- [scripts/check_port.py](scripts/check_port.py#L30-L40)

---
### Tools
There are **5 MCP-compatible tools**, each defined in a YAML file:

| **Tool** | **File** | **Purpose** |
|----------|----------|-------------|
| codebase-memory | `tools/codebase-memory.yaml` | Codebase indexing and memory. |
| context7 | `tools/context7.yaml` | Context7 MCP server for documentation. |
| deepwiki | `tools/deepwiki.yaml` | DeepWiki MCP server for knowledge. |
| ansible | `tools/ansible.yaml` | Ansible MCP server for execution. |
| trackboi | `tools/trackboi.yaml` | Trackboi MCP server for task tracking. |

Sources:
- [MIGRATION.md](MIGRATION.md#L180-L190)
- [agent.yaml](agent.yaml#L20-L25)

---
### Configs
There are **3 runtime variant configs**, each mapping abstract capabilities to runtime-specific tools:

| **Config** | **File** | **Purpose** |
|------------|----------|-------------|
| Default | `config/default.yaml` | Runtime-neutral abstract capabilities. |
| Mistral Vibe | `config/mistral-vibe.yaml` | Mistral Vibe tool mappings and permissions. |
| Antigravity CLI | `config/antigravity-cli.yaml` | Antigravity CLI tool mappings and permissions. |

Sources:
- [config/default.yaml](config/default.yaml)
- [config/mistral-vibe.yaml](config/mistral-vibe.yaml)
- [config/antigravity-cli.yaml](config/antigravity-cli.yaml)

---
### Workflows
There are **2 workflows**, defining the **pipeline** and **discovery gate**:

| **Workflow** | **File** | **Purpose** |
|--------------|----------|-------------|
| Pipeline | `workflows/ansible-manager-pipeline.yaml` | Structured YAML pipeline (Scout → Architect). |
| Discovery Gate | `workflows/discovery-gate.md` | Narrative workflow for project discovery. |

Sources:
- [MIGRATION.md](MIGRATION.md#L180-L190)
- [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml)

---
### Scripts
There is **1 script** for validating the port:

| **Script** | **File** | **Purpose** |
|------------|----------|-------------|
| Port Check | `scripts/check_port.py` | Validates the port inventory and name mapping. |

Sources: [scripts/check_port.py](scripts/check_port.py)

---
### Additional Directories
The following directories contain **compliance**, **knowledge**, **memory**, and **hooks** configurations:

| **Directory** | **Purpose** |
|---------------|-------------|
| `compliance/` | Regulatory maps, risk assessments, and validation schedules. |
| `knowledge/` | Knowledge index and documents. |
| `memory/` | Memory configurations and archives. |
| `hooks/` | Hook scripts for session start and error handling. |

Sources: [MIGRATION.md](MIGRATION.md#L180-L190)

---
## Validation and Verification

The **port inventory** and **name mapping** are validated by the [`scripts/check_port.py`](scripts/check_port.py) script. This script ensures:
1. **No old names** (e.g., `ansible-lead`) remain in the repository, except in `MIGRATION.md` and `check_port.py`.
2. **All sub-agents** have the required files (`agent.yaml`, `SOUL.md`, `RULES.md`, `DUTIES.md`).
3. **All skills** have valid `SKILL.md` files with proper frontmatter and references.
4. **Workflows** are structured correctly (acyclic, all phases in order).
5. **Variant configs** map all 8 abstract capabilities to verified tool names.
6. **Documentation** (`MIGRATION.md`, `README.md`) covers all source items and layout topics.

To run the validation:
```bash
python3 scripts/check_port.py all
```

Sources: [scripts/check_port.py](scripts/check_port.py)

---
## What Was Moved vs. Trimmed

### Moved (Kept in Full)
- All **hard rules** (1–9) from the root prompt.
- All **15 implementation patterns** with worked examples.
- All **gate criteria** and **phase methodologies** (e.g., scout's graph discipline, specifier's budget table).
- All **gate checklists** (verbatim in intent).

Sources: [MIGRATION.md](MIGRATION.md#L150-L160)

---
### Trimmed (Dropped with Reason)
- **Runtime-specific tool chatter**: "Generated by Mistral Vibe" commit footers, literal spawn signatures.
- **Duplicated prose**: Repeated 15-pattern lists, gate criteria.
- **Stale examples**: Tailscale walkthrough, repo-specific references.
- **sift-graph run artifacts** (`output/`): Runtime data, not agent definition.

Sources: [MIGRATION.md](MIGRATION.md#L160-L170)

---
## Next Steps

For a deeper understanding of the **migration process** and **spec conformance**, refer to:
- [Migration from Mistral Vibe to OpenGAP: Spec Checks and Schema Conformance](20-migration-from-mistral-vibe-to-opengap-spec-checks-and-schema-conformance)

For details on **runtime configurations** and **capability mappings**, see:
- [Configuring Runtimes: Mistral Vibe, Antigravity CLI, and Defaults](3-configuring-runtimes-mistral-vibe-antigravity-cli-and-defaults)
- [Mapping Abstract Capabilities to Runtime Tools](4-mapping-abstract-capabilities-to-runtime-tools)

For the **pipeline structure** and **workflow details**, explore:
- [The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect)
- [Structured Workflow: Steps, Gates, and Conditions in `ansible-manager-pipeline.yaml`](12-structured-workflow-steps-gates-and-conditions-in-ansible-manager-pipeline-yaml)