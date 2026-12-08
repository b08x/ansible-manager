This page details the **hooks** and **scripts** used in the `ansible-manager` repository to manage session initialization, error handling, and port integrity validation. These components ensure operational consistency, compliance with OpenGAP standards, and the integrity of the migrated codebase.

---

## Hooks Architecture Overview

The `ansible-manager` repository uses a **hook-based system** to automate session-level actions. Hooks are defined in [`hooks/hooks.yaml`](hooks/hooks.yaml#L1-L14) and are triggered at specific points in the agent's lifecycle. The system supports two primary hooks:

| Hook Type | Script | Description | Timeout (s) | Compliance | Fail-Open |
|-----------|--------|-------------|-------------|------------|-----------|
| `on_session_start` | [`scripts/on-start.sh`](hooks/scripts/on-start.sh#L1-L5) | Initializes session context | 10 | `false` | `true` |
| `on_error` | [`scripts/on-error.sh`](hooks/scripts/on-error.sh#L1-L5) | Handles errors and escalates if needed | 10 | `false` | `true` |

**Key Observations**:
- Both hooks are **non-compliant** (`compliance: false`), meaning they do not enforce strict adherence to OpenGAP's Segregation of Duties (SoD) policies.
- Both hooks are **fail-open** (`fail_open: true`), ensuring the system continues operation even if the hook fails.
- The scripts are minimal and currently **pass through** all inputs without modification, returning a default `allow` action.

**Mermaid Diagram: Hook Flow**
```mermaid
flowchart TD
    A[Session Start] -->|Triggers| B[on-start.sh]
    B -->|Returns| C[{"action": "allow", "modifications": null}]
    D[Error Detected] -->|Triggers| E[on-error.sh]
    E -->|Returns| F[{"action": "allow", "modifications": null}]
```

Sources: [hooks/hooks.yaml](hooks/hooks.yaml#L1-L14), [hooks/scripts/on-start.sh](hooks/scripts/on-start.sh#L1-L5), [hooks/scripts/on-error.sh](hooks/scripts/on-error.sh#L1-L5)

---

## Session Start Hook: `on-start.sh`

The **session start hook** is responsible for initializing the session context. Currently, the script:
1. Reads the input from `stdin` (e.g., session metadata or configuration).
2. Returns a JSON response with:
   - `action: "allow"` (proceeds with the session).
   - `modifications: null` (no changes to the input).

**Script Content**:
```bash
#!/usr/bin/env bash
set -euo pipefail
INPUT=$(cat)
echo '{"action": "allow", "modifications": null}'
```

**Purpose**:
- Ensures the session is properly initialized before any agent or workflow execution.
- Can be extended to validate session parameters, log initialization, or inject default configurations.

**Future Extensions**:
- Add **session validation** (e.g., check for required environment variables).
- Log session start events to [`compliance/audit-log.yaml`](compliance/audit-log.yaml).
- Inject **default runtime configurations** (e.g., from [`config/default.yaml`](config/default.yaml)).

Sources: [hooks/scripts/on-start.sh](hooks/scripts/on-start.sh#L1-L5)

---

## Error Handling Hook: `on-error.sh`

The **error handling hook** is triggered when an error occurs during agent execution. Currently, the script:
1. Reads the error input from `stdin`.
2. Returns a JSON response with:
   - `action: "allow"` (continues execution despite the error).
   - `modifications: null` (no changes to the error context).

**Script Content**:
```bash
#!/usr/bin/env bash
set -euo pipefail
INPUT=$(cat)
echo '{"action": "allow", "modifications": null}'
```

**Purpose**:
- Provides a **centralized error handling mechanism** for the pipeline.
- Can be extended to:
  - **Escalate errors** to the orchestrator or user.
  - **Log errors** to [`compliance/audit-log.yaml`](compliance/audit-log.yaml).
  - **Retry failed operations** or trigger fallback workflows.

**Integration with Pipeline**:
The [`ansible-manager-pipeline.yaml`](workflows/ansible-manager-pipeline.yaml#L78-L82) defines **cross-cutting error handling rules**:
- **`on_gate_failure`**: Returns the card to the responsible phase with feedback.
- **`on_blocker`**: Pauses all downstream cards and resolves the blocker first.
- **`on_stale_project_facts`**: Routes back to the `discover` step to refresh the project skill.
- **`on_unexpected_phase_finding`**: Routes back to the phase where the issue originated.

Sources: [hooks/scripts/on-error.sh](hooks/scripts/on-error.sh#L1-L5), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L78-L82)

---

## Port Integrity Checks: `check_port.py`

The [`scripts/check_port.py`](scripts/check_port.py#L1-L472) script is a **comprehensive validation tool** for ensuring the integrity of the migrated `ansible-manager` codebase. It verifies compliance with **25 facts** defined in the OpenGAP specification and the migration requirements.

### Key Features

| Check Category | Description | Facts Covered |
|----------------|-------------|---------------|
| **Names** | Validates naming conventions (no old names, backups, or placeholders). | Fact 6, 25 |
| **Agents** | Ensures all 8 sub-agents and root files are present. | Facts 4, 5 |
| **Skills** | Validates SKILL.md structure, frontmatter, and references. | Facts 10-14 |
| **Workflows** | Checks pipeline structure, acyclicity, and phase order. | Fact 8 |
| **Variants** | Validates runtime configurations (Mistral Vibe, Antigravity CLI). | Facts 15-20 |
| **Docs** | Ensures MIGRATION.md and README.md cover all source items. | Fact 22 |
| **Vibe** | Verifies `~/.vibe` directory integrity against a baseline. | Fact 25 |

**Mermaid Diagram: Port Integrity Check Flow**
```mermaid
flowchart TD
    A[check_port.py] --> B[check_names]
    A --> C[check_agents]
    A --> D[check_skills]
    A --> E[check_workflows]
    A --> F[check_variants]
    A --> G[check_docs]
    A --> H[check_vibe]
    B -->|Fails| I[FAILURES List]
    C -->|Fails| I
    D -->|Fails| I
    E -->|Fails| I
    F -->|Fails| I
    G -->|Fails| I
    H -->|Fails| I
    I -->|Non-empty| J[Exit Code 1]
    A -->|All Pass| K[Exit Code 0]
```

### Usage
```bash
# Run all checks
python3 scripts/check_port.py all

# Run specific checks
python3 scripts/check_port.py names
python3 scripts/check_port.py agents
python3 scripts/check_port.py skills
python3 scripts/check_port.py workflows
python3 scripts/check_port.py variants
python3 scripts/check_port.py docs
python3 scripts/check_port.py vibe
```

### Example Output
```
[names] fact 6 — no old name, no backups, no placeholders, no unported agents
  ok    no old names, no backup artifacts, no placeholder text
[agents] facts 4-5 — sub-agent directories with all four files
  ok    agents/ansible-scout/ complete (agent.yaml, SOUL.md, RULES.md, DUTIES.md)
  ...
✓ check passed
```

### Key Validations
1. **Naming Conventions**:
   - No references to the old `ansible-lead` name (except in `MIGRATION.md` and `check_port.py`).
   - No backup files (`.bak`, `~`, or `#` prefixes).
   - No non-Ansible agents (e.g., `typescript-lead`, `osbuild-*`).

2. **Agent Structure**:
   - All 8 sub-agents (`ansible-scout`, `ansible-specifier`, etc.) must have:
     - `agent.yaml`
     - `SOUL.md`
     - `RULES.md`
     - `DUTIES.md`
   - Root-level files (`agent.yaml`, `SOUL.md`, `RULES.md`, etc.) must exist.

3. **Skills Validation**:
   - All 5 skills (`git-commit`, `sift-graph`, etc.) must have:
     - A valid `SKILL.md` with frontmatter (`name`, `description`).
     - Body size ≤ ~5 KB.
     - No Vibe-only frontmatter keys (`user-invocable`, `allowed-tools`, `compatibility`).
     - All referenced paths must exist.

4. **Workflow Validation**:
   - Pipeline must be a **list-form YAML** with:
     - Unique step IDs.
     - Acyclic `depends_on` graph.
     - Phases in order: `Scout → Specifier → Implementer → Cleaner → Hardener → QA → Architect`.

5. **Variant Configurations**:
   - Both `mistral-vibe.yaml` and `antigravity-cli.yaml` must:
     - Map all 8 abstract capabilities (`read`, `write`, `edit`, etc.) to verified tool names.
     - Include permissions (`allow`, `ask`, `deny`).

6. **Documentation**:
   - `MIGRATION.md` must map all source items (agents, prompts, skills).
   - `README.md` must cover key topics (`agents/`, `The pipeline`, `mistral-vibe`, `antigravity-cli`).

7. **Vibe Integrity**:
   - Compares `~/.vibe` directory against a baseline checksum (`/tmp/opencode/vibe-baseline.sha256`).
   - Reports changes, additions, or deletions.

Sources: [scripts/check_port.py](scripts/check_port.py#L1-L472)

---

## Integration with OpenGAP Validation

The `check_port.py` script complements the **`opengap validate`** command by covering **facts not checked by the OpenGAP validator**. For example:
- `opengap validate` checks **schema compliance** (e.g., `agent.yaml` fields).
- `check_port.py` checks **migration-specific facts** (e.g., no old names, phase order).

**Recommended Workflow**:
```bash
# 1. Validate OpenGAP schema compliance
opengap validate

# 2. Validate port integrity
python3 scripts/check_port.py all

# 3. Validate compliance (SoD, supervision)
opengap validate --compliance
```

Sources: [README.md](README.md#L50-L55), [MIGRATION.md](MIGRATION.md#L1-L100)

---
## Next Steps

- **Extend Hooks**: Enhance `on-start.sh` and `on-error.sh` to include **logging**, **validation**, and **escalation** logic.
- **Automate Checks**: Integrate `check_port.py` into a **CI/CD pipeline** (e.g., GitHub Actions) to run on every commit.
- **Explore Error Handling**: Review the [Error Handling: Gate Failures, Blockers, and Stale Project Facts](14-error-handling-gate-failures-blockers-and-stale-project-facts) page for deeper insights into pipeline-level error management.
- **Validate Runtime Configs**: See [Configuring Runtimes: Mistral Vibe, Antigravity CLI, and Defaults](3-configuring-runtimes-mistral-vibe-antigravity-cli-and-defaults) for details on runtime-specific tool mappings.