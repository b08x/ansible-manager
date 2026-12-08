This page documents the systematic migration of the `ansible-lead` agent family from Mistral Vibe's `~/.vibe` environment to the runtime-neutral OpenGAP agent **ansible-manager**, focusing on specification verification, schema conformance fixes, and architectural alignment with OpenGAP standards.

---

## Migration Overview and Scope

The migration treated `~/.vibe` as a **read-only source** with a checksum snapshot captured before porting. All file shapes, field families, and behavioral rules were verified against the official OpenGAP specification (Context7 `/open-gitagent/opengap` — `spec/SPECIFICATION.md` and `docs.md`) **prior** to writing workflow and manifest content. The migration scope included 8 sub-agents, 5 skills, 5 tools, 3 runtime configs, and 2 workflows, with explicit old-to-new name mapping and justification for all trims.

**Architectural Positioning**:
The migration preserves the **orchestrator-centric 6-phase pipeline** (Scout → Specifier → Implementer → Cleaner → Hardener → QA → Architect) while adapting to OpenGAP's **Segregation of Duties (SoD)**, **structured workflows**, and **runtime-neutral capability mapping**. The root `agent.yaml` serves as the orchestrator, delegating to phase-specific sub-agents with strict role-based isolation.

```mermaid
graph TD
    A[Mistral Vibe Source] -->|Read-Only Snapshot| B[Spec Check]
    B --> C[Schema Conformance Fixes]
    C --> D[OpenGAP ansible-manager]
    D --> E[Validation: opengap validate]
    E --> F[Port Inventory Verification]
    
    subgraph OpenGAP Components
        D --> D1[agent.yaml + SOUL.md/RULES.md]
        D --> D2[agents/* (8 sub-agents)]
        D --> D3[skills/* (5)]
        D --> D4[tools/* (5)]
        D --> D5[config/* (3 variants)]
        D --> D6[workflows/* (2)]
    end
```

Sources: [MIGRATION.md](MIGRATION.md#L1-L10)

---

## Specification Verification

### OpenGAP Spec Alignment
All file shapes and field families were cross-referenced with the OpenGAP specification to ensure compliance. The verification covered:

| **Field Family**               | **Spec Source**                                                                 | **Confirmation**                                                                                     |
|--------------------------------|---------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------|
| Directory structure            | `docs.md` ("Directory Structure")                                               | Only `agent.yaml` + `SOUL.md` required; all other directories are optional but validated.          |
| `agent.yaml` fields            | `spec/SPECIFICATION.md` ("The Manifest > Optional Fields")                     | `extends`, `dependencies`, `skills`, `tools`, `agents`, `delegation.mode`, `model.*`, `runtime.*` |
| Segregation of Duties (SoD)    | `spec/SPECIFICATION.md` ("Segregation of duties")                               | Roles, conflicts, assignments, isolation, and handoffs validated against closed enums.            |
| Structured workflows           | `spec/SPECIFICATION.md` ("10. Workflows > Structured Format (YAML)")           | List-form `steps:` with `id`, `action`, `depends_on`, `conditions`, `inputs`, `outputs`, `runner`. |
| Workflow file extensions       | `docs.md` ("workflows/")                                                        | Structured workflows: `.yaml`; narrative workflows: `.md`.                                          |
| Skill frontmatter              | `spec/SPECIFICATION.md` ("7. Skills — Agent Skills Open Standard > SKILL.md")   | Required: `name` (kebab-case ≤64), `description` (≤1024); optional: `license`, `compatibility`.      |
| Tool YAML                      | `spec/SPECIFICATION.md` ("8. Tools > Tool Schema")                              | `name`, `description`, `version`, `input_schema`, `output_schema`, `implementation`.               |
| Knowledge index                | `docs.md`                                                                       | `index.yaml` with `documents: []` + `always_load` flags.                                            |

**Runtime Tool Verification**:
Tool names were confirmed against:
- **Mistral Vibe**: Context7 `/mistralai/mistral-vibe` (builtins: `read_file`, `write_file`, `edit`, `bash`, `todo`, `ask_user_question`, `agents.spawn`).
- **Antigravity CLI**: Context7 `/websites/antigravity_google_cli` (agent-facing tools: `view_file`, `write_to_file`, `replace_file_content`, `grep_search`, `run_command`, `invoke_subagent`, `ask_permission`).

Sources: [MIGRATION.md](MIGRATION.md#L12-L30)

---

## Schema-Conformance Fixes

The first `opengap validate` pass (CLI 0.5.0) identified schema constraints that required fixes. Below are the **critical corrections** applied to `agent.yaml`, sub-agent manifests, tools, and workflows:

| **Field**                          | **Issue**                                                                                     | **Fix Applied**                                                                                     | **Files Affected**                          |
|------------------------------------|-----------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------|--------------------------------------------|
| `supervision.review_cadence`       | Enum constraint (`daily|weekly|monthly|quarterly|semi_annual|annual`)                          | `per_gate` → `daily` (closest cadence; per-gate behavior retained in workflows).                   | `agent.yaml`                                |
| `supervision.escalation_triggers`  | `oneOf` constraint (single-key objects)                                                       | Three context triggers → three `custom:` natural-language entries.                                | `agent.yaml`                                |
| `communications.type`              | Enum constraint                                                                               | `reporting` → `correspondence`.                                                                     | `agent.yaml`                                |
| SoD `permissions`                  | Closed enum (`create|submit|review|approve|reject|execute|audit|report`)                     | Free-form permissions mapped to enum; role descriptions retain nuance.                           | `agent.yaml`, sub-agent `agent.yaml` files |
| SoD `handoffs.required_roles`      | Minimum 2 roles required                                                                      | `commit` handoff (orchestrator-only) moved to `RULES.md` ("Git Discipline").                       | `agent.yaml`                                |
| SoD `assignments`                  | Must reference agents in `agents:` section                                                    | Root agent's orchestrator assignment moved to `DUTIES.md`; validator note acknowledged.           | `agent.yaml`                                |
| Sub-agent manifests                | Root-level `skills:`/`tools:` references invalid                                              | Removed; delegated skill/tool names retained in `DUTIES.md` and phase descriptions.               | `agents/*/agent.yaml`                       |
| Tool `implementation`              | Requires `type: mcp_server` + `url` (no additional properties)                                | MCP tool YAMLs standardized to `type: mcp_server, url: stdio://<server>`.                         | `tools/*.yaml`                              |
| Goal tracker                       | Old family name in path, `goalSlug`, and Q&A records                                          | Renamed to `goals/port-ansible-manager-to-opengap/`; slugs and prose updated.                       | `goals/`                                    |

**Validation Workflow**:
```mermaid
flowchart TD
    A[Write Manifests] --> B[Run opengap validate]
    B -->|Fails| C[Apply Schema Fixes]
    C --> B
    B -->|Passes| D[Proceed to Port Inventory]
```

Sources: [MIGRATION.md](MIGRATION.md#L32-L60)

---

## Old-to-New Name Mapping

The migration included a **comprehensive rename** of all agents, prompts, and skills to align with OpenGAP conventions. Below is the **exact mapping**:

| **Old (Mistral Vibe)**               | **New (OpenGAP)**                          | **Notes**                                                                                     |
|--------------------------------------|--------------------------------------------|-----------------------------------------------------------------------------------------------|
| `agents/ansible-lead.toml`           | Root `agent.yaml` + `SOUL.md`/`RULES.md`/`PROMPT.md`/`AGENTS.md` + `DUTIES.md` | Orchestrator profile → orchestrator role.                                                     |
| `agents/ansible-lead-scout.toml`     | `agents/ansible-scout/`                    |                                                                                               |
| `agents/ansible-lead-specifier.toml` | `agents/ansible-specifier/`                |                                                                                               |
| `agents/ansible-lead-implementer.toml` | `agents/ansible-implementer/`            |                                                                                               |
| `agents/ansible-lead-cleaner.toml`   | `agents/ansible-cleaner/`                 |                                                                                               |
| `agents/ansible-lead-hardener.toml`  | `agents/ansible-hardener/`                 |                                                                                               |
| `agents/ansible-lead-qa.toml`        | `agents/ansible-qa/`                       |                                                                                               |
| `agents/ansible-lead-architect.toml`| `agents/ansible-architect/`                |                                                                                               |
| `agents/ansible-builder.toml`        | `agents/ansible-builder/`                 | Kept original name.                                                                           |
| `prompts/ansible-lead.md`            | Root `SOUL.md`, `RULES.md`, `PROMPT.md`, `AGENTS.md`, `workflows/*` | Section-by-section decomposition.                                                             |
| `prompts/ansible-lead-{phase}.md`    | `agents/<new>/SOUL.md + RULES.md + DUTIES.md` | Per-phase decomposition.                                                                      |
| `skills/git-commit`                  | `skills/git-commit/` + `config/mistral-vibe.yaml` | Variant defaults added.                                                                       |
| `skills/sift-graph`                  | `skills/sift-graph/` (+ `references/`, `scripts/`, `examples/`) | Run artifacts (`output/`) excluded.                                                           |
| `skills/ansible-patterns-anti-patterns` | `skills/ansible-patterns-anti-patterns/` (+ `references/`) | Catalog moved to `references/patterns.md`.                                                   |
| `skills/ist-gray-iac-ansible`       | `skills/ist-gray-iac-ansible/` (+ `references/`, `scripts/`) |                                                                                               |

**Safety Classification**:
The migration preserved the **safety classifications** from the original TOMLs:
- **Neutral**: `ansible-scout`, `ansible-specifier`, `ansible-qa`, `ansible-architect`
- **Destructive**: `ansible-implementer`, `ansible-cleaner`, `ansible-hardener`, `ansible-builder`

Sources: [MIGRATION.md](MIGRATION.md#L62-L100)

---

## Capability Mapping Across Runtimes

The migration introduced a **runtime-neutral capability abstraction** in `config/default.yaml`, mapped to runtime-specific tools in `config/mistral-vibe.yaml` and `config/antigravity-cli.yaml`. Below is the **capability-to-tool mapping**:

| **Abstract Capability** | **Default Description**                          | **Mistral Vibe Tool** | **Antigravity CLI Tool** |
|-------------------------|--------------------------------------------------|-----------------------|--------------------------|
| `read`                  | Read-only file access                            | `read_file`           | `view_file`              |
| `write`                 | Create new files                                 | `write_file`          | `write_to_file`          |
| `edit`                  | Modify existing files                            | `edit`                | `replace_file_content`   |
| `search`                | Code search (grep/ripgrep fallback)              | `bash`                | `grep_search`            |
| `shell`                 | Execute allowlisted shell commands               | `bash`                | `run_command`            |
| `delegate`              | Spawn sub-agents                                 | `agents.spawn`       | `invoke_subagent`        |
| `ask-user`              | Present questions/approval gates                 | `ask_user_question`   | `ask_permission`         |
| `todo`                  | Maintain task list                               | `todo`                | `run_command`            |

**Permission Model**:
- **Mistral Vibe**: Uses `permission: always|ask` + `allowlist` for tools like `bash`.
- **Antigravity CLI**: Uses `permissions.allow|ask|deny` with regex patterns (e.g., `command(regex:ansible-playbook .* --check)`).

```mermaid
graph LR
    A[Abstract Capabilities] --> B[config/default.yaml]
    B --> C[config/mistral-vibe.yaml]
    B --> D[config/antigravity-cli.yaml]
    C --> E[Mistral Vibe Tools]
    D --> F[Antigravity CLI Tools]
```

Sources: [config/default.yaml](config/default.yaml#L1-L27), [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L1-L110), [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L1-L75)

---
## Port Inventory Verification

The migration produced a **verifiable port inventory** with the following structure:

| **Component**       | **Count** | **Files**                                                                                     | **Validation Method**                          |
|---------------------|-----------|-----------------------------------------------------------------------------------------------|-----------------------------------------------|
| Root                | 1         | `agent.yaml`, `SOUL.md`, `RULES.md`, `PROMPT.md`, `AGENTS.md`, `DUTIES.md`, `README.md`      | Manual + `check_port.py`                      |
| Sub-agents          | 8         | `agents/{ansible-scout,...,ansible-builder}/{agent.yaml,SOUL.md,RULES.md,DUTIES.md}`         | `check_port.py` (facts 4-5)                   |
| Skills              | 5         | `skills/{git-commit,...,ansible-builder}/SKILL.md` (+ `references/`, `scripts/`, `examples/`) | `check_port.py` (facts 10-14)                 |
| Tools               | 5         | `tools/{codebase-memory,context7,deepwiki,ansible,trackboi}.yaml`                            | `opengap validate` + `check_port.py`          |
| Configs             | 3         | `config/{default,mistral-vibe,antigravity-cli}.yaml`                                           | `check_port.py` (facts 15-20)                 |
| Workflows           | 2         | `workflows/{ansible-manager-pipeline.yaml,discovery-gate.md}`                                | `check_port.py` (fact 8)                      |
| Scripts             | 1         | `scripts/check_port.py`                                                                         | Standalone execution                          |

**Verification Script**:
The [`scripts/check_port.py`](scripts/check_port.py) script validates:
1. **Names**: No old `ansible-lead` references, no backup files, no placeholders (fact 6).
2. **Agents**: All 8 sub-agent directories with required files (facts 4-5).
3. **Skills**: Valid frontmatter, body size, no vibe-only keys, reference paths exist (facts 10-14).
4. **Workflows**: Structured YAML pipeline with acyclic `depends_on` graph (fact 8).
5. **Variants**: All 8 capabilities mapped to verified tool names (facts 15-20).
6. **Docs**: `MIGRATION.md` covers all source items; `README.md` explains layout (facts 22-23).
7. **Vibe Baseline**: `~/.vibe` unchanged vs. checksum (fact 25).

Sources: [scripts/check_port.py](scripts/check_port.py#L1-L472)

---
## Judgment-Facts Review Checklist

The migration addressed all **judgment facts** with explicit evidence:

| **Fact** | **Review Evidence**                                                                                     |
|----------|---------------------------------------------------------------------------------------------------------|
| **3**    | Root `SOUL.md` holds identity; `RULES.md` holds must-always/never; `PROMPT.md` holds default framing. |
| **9**    | `workflows/ansible-manager-pipeline.yaml` uses list-form steps with `id`, `action`, `depends_on`.      |
| **17**   | `config/mistral-vibe.yaml` maps all 8 capabilities to verified Vibe tool names.                         |
| **20**   | All capabilities in `SOUL.md`/`RULES.md`/`workflows/` have mappings in both variant configs.           |
| **21**   | Every behavioral rule, phase gate, and handoff contract appears in the port (see sub-agent `RULES.md`).|
| **23**   | `MIGRATION.md` records old→new mapping for every agent, prompt, and skill.                              |

Sources: [MIGRATION.md](MIGRATION.md#L140-L151)

---
## Key Architectural Decisions

1. **Runtime Neutrality**:
   - Abstract capabilities defined in `config/default.yaml` are **runtime-agnostic**.
   - Runtime-specific mappings (Mistral Vibe, Antigravity CLI) are isolated in `config/*.yaml`.

2. **Segregation of Duties**:
   - **Roles**: Orchestrator, Maker, Checker, Auditor, Executor.
   - **Conflicts**: Orchestrator ≠ Maker; Maker ≠ Checker/Auditor; Executor ≠ Checker/Auditor.
   - **Assignments**: Each sub-agent assigned to 1-2 roles (e.g., `ansible-specifier`: Maker).

3. **Workflow Structure**:
   - **Structured**: `workflows/ansible-manager-pipeline.yaml` (list-form steps, acyclic graph).
   - **Narrative**: `workflows/discovery-gate.md` (human review gate).

4. **Validation**:
   - **Schema**: `opengap validate` for YAML/frontmatter conformance.
   - **Port**: `scripts/check_port.py` for migration-specific facts.

---
## Next Steps

For further exploration of the migration's impact on workflows and runtime configurations:
- [Configuring Runtimes: Mistral Vibe, Antigravity CLI, and Defaults](3-configuring-runtimes-mistral-vibe-antigravity-cli-and-defaults)
- [Mapping Abstract Capabilities to Runtime Tools](4-mapping-abstract-capabilities-to-runtime-tools)
- [Old-to-New Name Mapping and Port Inventory](21-old-to-new-name-mapping-and-port-inventory)