This page defines the **audit logging mechanisms** and **recordkeeping policies** for the `ansible-manager` agent family, ensuring transparency, compliance, and traceability across the discovery-gated 6-phase pipeline. It covers structured logging, retention rules, compliance alignment, and tool-specific implementations.

---

## Audit Logging Mechanisms

### Structured JSON Logging
The `ansible-manager` agent enforces **structured JSON logging** for all actions, decisions, and errors. Logging is explicitly enabled in the root `agent.yaml` configuration, capturing:
- **Prompts and responses** (user inputs and agent outputs)
- **Tool calls** (MCP tool invocations, e.g., `codebase-memory`, `ansible`, `trackboi`)
- **Decision pathways** (gate passes/failures, evidence verification, phase transitions)
- **Model version** (LLM model used for inference)
- **Timestamps** (ISO 8601 format with timezone)

This ensures **full traceability** of every interaction, from user requests to sub-agent delegations and final reconciliations.
Sources: [agent.yaml](agent.yaml#L80-L92)

### Crush Runtime Logs
The `.crush/` directory contains **runtime logs** for the MCP client and session management. These logs are written in **structured JSON format** and include:
- **MCP client initialization** (success/failure events)
- **Model provider calls** (model name, provider, and invocation timestamps)
- **Skill turn summaries** (session ID, prompt length, active/loaded skills)

Example log entry:
```json
{
  "time": "2026-12-07T14:46:18.864005013-05:00",
  "level": "INFO",
  "msg": "Initializing MCP clients"
}
```
Sources: [.crush/logs/crush.log](.crush/logs/crush.log#L1-L10)

### Pipeline Gate Logging
The `ansible-manager-pipeline.yaml` defines **gates** (e.g., `discovery_gate`, `design_gate`) that enforce **evidence verification** before advancing phases. Logging occurs at:
- **Gate passes**: Evidence is reproduced and logged as verified.
- **Gate failures**: Failures are logged with specific feedback, and the card is returned to the responsible phase.
- **Blockers**: Downstream cards are paused, and the blocker is logged on the card.
- **Stale project facts**: The pipeline routes back to the `discover` step, logging the need for re-discovery.

Error handling rules:
- `on_gate_failure`: Log the failure and re-delegate with an **evidence-or-nothing** brief.
- `on_blocker`: Log the blocker and pause all downstream cards.
- `on_stale_project_facts`: Log the drift and trigger re-discovery.
Sources: [ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L70-L85)

---

## Recordkeeping Policies

### Retention and Storage
- **Retention Period**: All audit logs are retained for **1 year** (`retention_period: 1y`).
- **Log Format**: Structured JSON for machine readability and analysis.
- **Storage Location**:
  - **Crush logs**: `.crush/logs/crush.log`
  - **Pipeline logs**: Embedded in the orchestrator's session context (transcribed to the user).
  - **Sub-agent logs**: Sub-agents report evidence in their replies, which the orchestrator reproduces and logs.

Sources: [agent.yaml](agent.yaml#L85)

### Log Contents and Immutability
| **Category**               | **Included** | **Immutable** | **Source** |
|----------------------------|--------------|---------------|------------|
| Prompts and responses      | ✅ Yes       | ❌ No         | [agent.yaml](agent.yaml#L87) |
| Tool calls                 | ✅ Yes       | ❌ No         | [agent.yaml](agent.yaml#L88) |
| Decision pathways          | ✅ Yes       | ❌ No         | [agent.yaml](agent.yaml#L89) |
| Model version              | ✅ Yes       | ❌ No         | [agent.yaml](agent.yaml#L90) |
| Timestamps                 | ✅ Yes       | ❌ No         | [agent.yaml](agent.yaml#L91) |

**Immutability Note**: Logs are **not immutable** (`immutable: false`), meaning they can be modified or deleted by authorized personnel (e.g., for GDPR compliance or data redaction). However, the **pipeline's strict gate enforcement** ensures that tampering with logs would break evidence verification, triggering escalation.
Sources: [agent.yaml](agent.yaml#L80-L92)

---

## Compliance Alignment

### Risk Tier and Supervision
The `ansible-manager` operates under a **`standard` risk tier**, as defined in `compliance/risk-assessment.md`. This tier applies to agents that:
- Edit files in Ansible control repositories.
- Run **check-mode verification** (no host mutations).
- Delegate container builds (no direct high-impact actions).

**Supervision Controls**:
- **Human-in-the-loop**: Required for design approval, commit approval, and phase gate advancement.
- **Segregation of Duties (SoD)**: Enforced via role-based permissions (orchestrator, maker, checker, auditor, executor).
- **Kill Switch**: Enabled (`kill_switch: true`) to halt operations on critical failures.

Sources: [risk-assessment.md](compliance/risk-assessment.md#L1-L44), [agent.yaml](agent.yaml#L95-L142)

### Segregation of Duties (SoD) and Logging
Logging is **tied to role-based permissions** to ensure no single agent can both perform and audit work. The **conflict matrix** in `agent.yaml` and `DUTIES.md` enforces:
- **Orchestrator**: Logs gate decisions, evidence verification, and reconciliations (never performs phase work).
- **Maker**: Logs implementation actions (design, code, refactor, harden) but cannot verify or audit its own work.
- **Checker**: Logs verification results (scout, QA) but cannot modify implementation files.
- **Auditor**: Logs audit reports (architect) but cannot produce or verify phase work.
- **Executor**: Logs EE builds (ansible-builder) but cannot verify or audit its own builds.

**Handoff Workflows** (logged at each step):
1. **Design Approval**: Maker (specifier) → Human Review → Orchestrator logs approval.
2. **Phase Gate Advance**: Orchestrator reproduces evidence → Logs gate pass → Advances card.
3. **Verification Signoff**: Maker (implementer/cleaner/hardener) → Checker (QA) → Orchestrator logs results.
4. **EE Build**: Executor (builder) → Orchestrator logs build and verification.
5. **Commit**: Orchestrator logs the commit action (only on explicit user request).

Sources: [DUTIES.md](DUTIES.md#L1-L43), [agent.yaml](agent.yaml#L95-L142)

---
## Tool-Specific Logging

### MCP Tools
The `ansible-manager` uses **5 MCP-compatible tools**, each with logging implications:

| **Tool**            | **Purpose**                          | **Logging Behavior**                                                                 | **Source** |
|---------------------|--------------------------------------|--------------------------------------------------------------------------------------|------------|
| `ansible`           | Ansible best practices, linting      | Logs lint findings, environment facts, and navigator check-mode outputs.              | [tools/ansible.yaml](tools/ansible.yaml#L1-L45) |
| `codebase-memory`   | Graph-verified discovery             | Logs project indexing, coverage gaps, and symbol queries.                            | [tools/codebase-memory.yaml](tools/codebase-memory.yaml#L1-L54) |
| `context7`          | Contextual code references           | Logs reference lookups and snippet retrievals.                                       | [tools/context7.yaml](tools/context7.yaml) |
| `deepwiki`          | Documentation references             | Logs wiki queries and page retrievals.                                               | [tools/deepwiki.yaml](tools/deepwiki.yaml) |
| `trackboi`          | Kanban board management              | Logs board/card operations (create, move, comment) for tracking phase progress.       | [tools/trackboi.yaml](tools/trackboi.yaml#L1-L46) |

**Note**: All MCP tool invocations are logged as part of the **`tool_calls`** category in the structured JSON logs.
Sources: [tools/ansible.yaml](tools/ansible.yaml), [tools/codebase-memory.yaml](tools/codebase-memory.yaml), [tools/trackboi.yaml](tools/trackboi.yaml)

### Hooks and Scripts
The `hooks/` directory contains **session lifecycle scripts** with minimal logging:

| **Hook**          | **Script**               | **Logging Behavior**                                                                 | **Source** |
|-------------------|--------------------------|--------------------------------------------------------------------------------------|------------|
| `on_session_start`| `scripts/on-start.sh`    | Logs session initialization (JSON: `{"action": "allow", "modifications": null}`).   | [hooks/scripts/on-start.sh](hooks/scripts/on-start.sh#L1-L5) |
| `on_error`        | `scripts/on-error.sh`    | Logs error handling (JSON: `{"action": "allow", "modifications": null}`).            | [hooks/scripts/on-error.sh](hooks/scripts/on-error.sh#L1-L5) |

**Note**: These scripts are **stubs** and do not perform detailed audit logging. Their primary role is to **allow or block** actions, with logging delegated to the orchestrator.
Sources: [hooks/hooks.yaml](hooks/hooks.yaml#L1-L14), [hooks/scripts/on-start.sh](hooks/scripts/on-start.sh), [hooks/scripts/on-error.sh](hooks/scripts/on-error.sh)

---
## Pipeline-Specific Logging

### Discovery Gate
The **Discovery Gate** (`discovery-gate.md`) is the first **human decision point** in the pipeline. Logging occurs at:
1. **Project Skill Check**: The orchestrator logs whether the project skill exists and reflects the repository.
2. **Human Review**: The orchestrator logs the user's review of the Scout's inventory.
3. **Gate Pass/Fail**:
   - **Pass**: Logs the skill path, project summary, and conventions.
   - **Fail**: Logs contradictions, coverage gaps, or user disagreements, triggering re-discovery.

Sources: [discovery-gate.md](workflows/discovery-gate.md#L1-L40)

### Error Handling and Blockers
The pipeline defines **4 error scenarios** with logging requirements:

| **Scenario**               | **Logging Action**                                                                                     | **Source** |
|----------------------------|--------------------------------------------------------------------------------------------------------|------------|
| Gate Failure               | Log the failure, return the card to the responsible phase, and re-delegate with feedback.             | [ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L71-L73) |
| Blocker                    | Log the blocker, pause all downstream cards, and comment on the card.                                | [ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L74-L75) |
| Stale Project Facts        | Log the drift and route back to the `discover` step.                                                  | [ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L76) |
| Unexpected Phase Finding   | Log the issue and route back to the earlier phase.                                                     | [ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L77) |

---
## Visual Workflow: Audit Logging in the Pipeline

```mermaid
flowchart TD
    A[User Request] --> B[Orchestrator: Load Project Skill]
    B --> C[Delegate to Sub-Agent]
    C --> D[Sub-Agent: Perform Phase Work]
    D --> E[Sub-Agent: Return Evidence]
    E --> F[Orchestrator: Reproduce Evidence]
    F --> G{Gate Pass?}
    G -->|Yes| H[Log Decision Pathway\n- Structured JSON: prompts, tool calls, timestamps]
    G -->|No| I[Log Gate Failure\n- Error details, feedback, re-delegation]
    H --> J[Advance Phase]
    I --> K[Escalate to User]
    J --> L[Log Verification Results\n- Check-mode outputs, lint findings]
    L --> M[Commit on Explicit Request]
    M --> N[Log Commit Action\n- Files changed, timestamps]
    K --> O[Log Escalation\n- Reason, context]
    H --> P[Crush Log: Model Call\n- Model, provider, session ID]
    I --> Q[Crush Log: Error Event\n- Level, msg, error details]
```

---
## Next Steps
To deepen your understanding of how audit logging integrates with the broader compliance and governance framework, explore:
- [Compliance Framework: Risk Tier, Supervision, and Segregation of Duties](18-compliance-framework-risk-tier-supervision-and-segregation-of-duties)
- [Role of the Orchestrator: Delegation, Evidence Verification, and Reconciliation](7-role-of-the-orchestrator-delegation-evidence-verification-and-reconciliation)
- [Error Handling: Gate Failures, Blockers, and Stale Project Facts](14-error-handling-gate-failures-blockers-and-stale-project-facts)