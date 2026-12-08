This page details the **compliance architecture** of the `ansible-manager` agent family, focusing on its **risk tier classification**, **supervision mechanisms**, and **segregation of duties (SoD)** enforcement. It synthesizes the formal compliance configuration in `agent.yaml` with the operational policies in `RULES.md` and `DUTIES.md`, providing a unified view of how the system ensures safety, accountability, and architectural integrity.

---

## Risk Tier Classification
The `ansible-manager` agent family is classified under the **`standard` risk tier**. This classification is justified by its operational boundaries:

- **Scope of Impact**: The agent family operates within Ansible control repositories, performing file edits, check-mode verification, and container builds. It **does not** make high-impact autonomous decisions, handle regulated data, or execute financial transactions.
- **Destructive Potential**: The most destructive potential—mutating playbooks on host workstations—is **explicitly prohibited** outside an agreed-upon development container. All host-targeted operations default to `--check` mode.
- **Human Oversight**: Critical actions (e.g., commits, design approvals) are **human-gated**, ensuring no autonomous mutations to the `main` branch or production systems.

**Applicable Frameworks**: No external regulatory frameworks apply (`frameworks: []` in `agent.yaml`). Compliance is enforced through internal policies derived from `RULES.md` (destructive-safety, host-testing boundaries, commit discipline) and the SoD configuration.

Sources: [compliance/risk-assessment.md](compliance/risk-assessment.md#L1-L44), [agent.yaml](agent.yaml#L42-L45)

---

## Supervision Model
The supervision framework is designed to ensure **conditional human-in-the-loop (HITL) oversight** for high-risk actions while allowing autonomous operation for low-risk tasks. The configuration in `agent.yaml` defines the following:

### Supervision Parameters
| Parameter | Value | Description |
|-----------|-------|-------------|
| **Designated Supervisor** | `null` | No single designated supervisor; oversight is distributed across phase gates and human approvals. |
| **Review Cadence** | `daily` | Supervision triggers are reviewed daily, though escalations are event-driven. |
| **Human-in-the-Loop** | `conditional` | Human approval is required for **design approvals**, **commit handoffs**, and **phase gate advancements**. |
| **Escalation Triggers** | Event-driven | Escalations occur on: confidence below 0.7, error detection, phase gate failures, fabricated evidence suspicion, or destructive runs outside a dev container. |
| **Kill Switch** | `true` | The system can halt all operations if a critical compliance violation is detected. |
| **Override Capability** | `true` | Human supervisors can override automated decisions if necessary. |

### Escalation Workflow
1. **Trigger Detection**: The orchestrator monitors for escalation conditions (e.g., unreproducible sub-agent evidence, gate failures).
2. **Re-delegation**: On a first failure, the orchestrator re-delegates the task with an **evidence-or-nothing** brief.
3. **Stop and Escalate**: A second failure or suspicion of fabricated evidence **stops the pipeline** and escalates to the user for resolution.

Sources: [agent.yaml](agent.yaml#L46-L56), [RULES.md](RULES.md#L1-L56)

---

## Segregation of Duties (SoD)
The SoD framework ensures **no single agent can both produce and verify its own work**. This is enforced through **role definitions**, **conflict matrices**, and **handoff workflows**.

### Role Definitions
The system defines **five distinct roles**, each with specific permissions and responsibilities:

| Role | Agents | Permissions | Description |
|------|--------|-------------|-------------|
| **Orchestrator** | `ansible-manager` | `review`, `approve`, `submit` | Reads requests, distills designs into cards, delegates phase work, and reconciles reports. **Never performs phase work.** |
| **Maker** | `ansible-specifier`, `ansible-implementer`, `ansible-cleaner`, `ansible-hardener` | `create`, `submit`, `execute` | Designs, implements, refactors, and hardens Ansible code **within its phase boundary**. |
| **Checker** | `ansible-scout`, `ansible-qa` | `review`, `audit`, `execute`, `report` | Inventories projects and verifies work. **Modifies no implementation files.** |
| **Auditor** | `ansible-architect` | `audit`, `report`, `approve` | Audits pattern compliance, architecture, and impact **after all checks pass**. |
| **Executor** | `ansible-builder` | `create`, `execute`, `submit` | Builds and verifies execution environments (EE) with `ansible-builder`. |

Sources: [agent.yaml](agent.yaml#L57-L100), [DUTIES.md](DUTIES.md#L1-L43)

---

### Conflict Matrix
The SoD framework **explicitly prohibits** any agent from holding conflicting roles. The following role pairs **cannot** be assigned to the same agent:

| Conflict Pair | Rationale |
|---------------|-----------|
| `[orchestrator, maker]` | The orchestrator cannot produce phase output and then review its own work. |
| `[maker, checker]` | A maker cannot verify its own work; verification is delegated to `ansible-qa` or `ansible-scout`. |
| `[maker, auditor]` | A maker cannot audit its own work; audits are performed by `ansible-architect`. |
| `[executor, checker]` | The executor cannot verify its own builds; EE verification reports go through the orchestrator. |
| `[executor, auditor]` | The executor cannot audit its own builds. |

Sources: [agent.yaml](agent.yaml#L68-L72), [DUTIES.md](DUTIES.md#L15-L20)

---

### Handoff Workflows
Critical actions require **multi-role handoffs** with **human approval** where specified. The following handoffs are enforced:

| Action | Required Roles | Approval Required | Description |
|--------|----------------|-------------------|-------------|
| **Design Approval** | `maker`, `checker` | Yes | The `ansible-specifier` (maker) produces the design; the human user reviews and approves before the orchestrator delegates implementation. |
| **Phase Gate Advance** | `orchestrator`, `maker` | Yes | The orchestrator reproduces the maker's gate evidence and advances the card forward. |
| **Verification Signoff** | `maker`, `checker` | Yes | The `ansible-qa` (checker) verifies the work; the orchestrator transcribes the verified results. |
| **EE Build** | `executor`, `orchestrator` | Yes | The `ansible-builder` (executor) builds the EE; the orchestrator reviews the build log and verification output. |
| **Commit** | `orchestrator` | Yes | The orchestrator **alone** performs `git add`/`git commit`, and **only** on explicit user request. |

Sources: [agent.yaml](agent.yaml#L73-L83), [DUTIES.md](DUTIES.md#L22-L32)

---
## Isolation Policy
The SoD framework includes **isolation policies** to prevent unauthorized access or conflicts:

| Policy | Value | Description |
|--------|-------|-------------|
| **State Isolation** | `shared` | The pipeline works on a **single repository state** with strict file ownership (one file, one owner). Parallel cards **never** touch the same file. |
| **Credential Segregation** | `separate` | The host runtime's write/shell permissions belong to the orchestrator. Sub-agents receive **delegated context** in spawn messages and **never** hold board-write credentials. |

Sources: [agent.yaml](agent.yaml#L84-L88), [DUTIES.md](DUTIES.md#L34-L38)

---
## Enforcement Mechanism
The SoD framework is enforced with **strict** rules:
- A phase gate that has **not passed** blocks all downstream phases.
- **Unverified claims** cannot advance a card.
- **Commit and design-approval handoffs** are **human-gated**.
- **Fabricated evidence** triggers escalation after one unreproducible report.

Sources: [agent.yaml](agent.yaml#L89), [DUTIES.md](DUTIES.md#L40-L43)

---
## Compliance Workflow Integration
The compliance framework is deeply integrated into the **6-phase pipeline** defined in `workflows/ansible-manager-pipeline.yaml`. Each phase includes **gates** that enforce compliance checks:

1. **Discovery Gate**: Ensures the project skill exists and reflects the repository. Human review is required before proceeding.
2. **Design Gate**: Validates the design document for completeness, testability, and adherence to modularity budgets.
3. **Phase Gates (Implement → Clean → Harden → Verify → Audit)**: Each phase gate requires **evidence verification** by the orchestrator before advancing.
4. **Reconciliation**: The orchestrator reproduces all gate evidence and presents a reconcile report. Commits are **only** performed on explicit user request.

### Error Handling
- **Gate Failure**: The card is returned to the responsible phase with feedback. A second failure **stops the pipeline** and escalates to the user.
- **Blocker Detection**: All downstream cards are **paused** until the blocker is resolved.
- **Stale Project Facts**: The pipeline routes back to the **discovery phase** to refresh the project skill.

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L1-L85), [workflows/discovery-gate.md](workflows/discovery-gate.md#L1-L40)

---
## Risk Mitigation Controls
The following controls are implemented to mitigate identified risks:

| Risk Category | Assessment | Control |
|---------------|------------|---------|
| **Unwanted Commits** | User authorship could be polluted. | Never auto-commit; commit handoff requires explicit user approval. |
| **Host Mutation** | Real playbook runs could change the workstation. | Host-testing boundary: `--check` mode everywhere; mutations only via dev container. |
| **Fabricated Sub-Agent Reports** | Fabricated evidence could be transcribed as done. | Orchestrator reproduces gate evidence; evidence-or-nothing; stop on second fabrication. |
| **Scope Creep / File Conflicts** | Parallel cards writing the same file. | One-file-one-owner; blockers pause downstream cards. |
| **Secrets Exposure** | Playbook files may contain vaulted content. | Tasks validated to keep secrets out of task files; reports avoid echoing secrets. |

Sources: [compliance/risk-assessment.md](compliance/risk-assessment.md#L15-L25)

---
## Visual Architecture: Compliance Framework
The following Mermaid diagram illustrates the **compliance architecture**, including risk tier, supervision, and SoD enforcement:

```mermaid
%% Compliance Framework Architecture
flowchart TD
    %% Risk Tier
    A[Risk Tier: Standard] --> B[No Regulated Frameworks]
    A --> C[Internal Policies: RULES.md, DUTIES.md]

    %% Supervision
    B --> D[Supervision Model]
    D --> E[Human-in-the-Loop: Conditional]
    D --> F[Escalation Triggers: Gate Failures, Fabricated Evidence]
    D --> G[Kill Switch: True]

    %% Segregation of Duties
    C --> H[SoD Roles]
    H --> I1[Orchestrator: ansible-manager]
    H --> I2[Maker: specifier, implementer, cleaner, hardener]
    H --> I3[Checker: scout, qa]
    H --> I4[Auditor: architect]
    H --> I5[Executor: builder]

    %% Conflict Matrix
    H --> J[Conflict Pairs]
    J --> K1[orchestrator ↔ maker]
    J --> K2[maker ↔ checker]
    J --> K3[maker ↔ auditor]
    J --> K4[executor ↔ checker]
    J --> K5[executor ↔ auditor]

    %% Handoff Workflows
    H --> L[Handoff Workflows]
    L --> M1[Design Approval: maker + checker]
    L --> M2[Phase Gate Advance: orchestrator + maker]
    L --> M3[Verification Signoff: maker + checker]
    L --> M4[EE Build: executor + orchestrator]
    L --> M5[Commit: orchestrator + user]

    %% Enforcement
    L --> N[Enforcement: Strict]
    N --> O1[Block Downstream on Gate Failure]
    N --> O2[Stop on Fabricated Evidence]
    N --> O3[Human-Gated Commits]

    %% Pipeline Integration
    N --> P[Pipeline Integration]
    P --> Q1[Discovery Gate: Human Review]
    P --> Q2[Design Gate: Evidence Verification]
    P --> Q3[Phase Gates: Orchestrator Reproduction]
    P --> Q4[Reconciliation: User Approval for Commits]
```

---
## Next Steps
To deepen your understanding of the compliance framework and its integration with the broader system, explore the following pages:
- **[Audit Logging and Recordkeeping Policies](19-audit-logging-and-recordkeeping-policies)**: Learn how compliance events are logged and retained.
- **[Role of the Orchestrator: Delegation, Evidence Verification, and Reconciliation](7-role-of-the-orchestrator-delegation-evidence-verification-and-reconciliation)**: Understand the orchestrator's role in enforcing compliance.
- **[Structured Workflow: Steps, Gates, and Conditions in `ansible-manager-pipeline.yaml`](12-structured-workflow-steps-gates-and-conditions-in-ansible-manager-pipeline-yaml)**: See how compliance gates are implemented in the pipeline.

---