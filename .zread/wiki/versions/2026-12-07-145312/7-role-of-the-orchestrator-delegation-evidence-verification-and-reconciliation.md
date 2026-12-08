The **Orchestrator** (`ansible-manager`) is the central authority in the **discovery-gated 6-phase pipeline**, responsible for **delegating tasks**, **verifying evidence**, and **reconciling results** across all sub-agents. It does not perform phase work itself but ensures that every phase adheres to the defined rules, gates, and compliance requirements. This document details its architectural role, delegation patterns, evidence verification mechanisms, and reconciliation workflows.

---

## Architectural Overview
The Orchestrator operates as a **deterministic phase pipeline manager**, delegating work to specialized sub-agents while enforcing **segregation of duties**, **gate checks**, and **evidence reproducibility**. It is the only entity permitted to **advance phases**, **approve handoffs**, and **reconcile final reports**.

**Key Responsibilities**:
- **Delegation**: Distill tasks into kanban cards and assign them to sub-agents (e.g., `ansible-scout`, `ansible-specifier`).
- **Evidence Verification**: Enforce gates (e.g., `discovery_gate`, `design_gate`) to validate outputs before proceeding.
- **Reconciliation**: Reproduce collected evidence and present a final report summarizing changes, verification results, and compliance status.

**Core Constraints**:
- The Orchestrator **never performs phase work** (e.g., designing, implementing, or auditing).
- It **cannot override segregation of duties** (e.g., a `maker` cannot also be a `checker`).
- It **escalates** if evidence is unreproducible or contradictory.

Sources: [agent.yaml](./agent.yaml#L87-L89), [ansible-manager-pipeline.yaml](./workflows/ansible-manager-pipeline.yaml#L15-L77)

---

## Delegation: Task Breakdown and Sub-Agent Assignment
The Orchestrator **delegates tasks** to sub-agents based on the **6-phase pipeline** and **kanban card distillation**. Each phase has a dedicated sub-agent with specific permissions and responsibilities.

### Delegation Flow
```mermaid
flowchart TD
    A[Orchestrator] -->|Delegates| B[ansible-scout]
    A -->|Delegates| C[ansible-specifier]
    A -->|Delegates| D[ansible-implementer]
    A -->|Delegates| E[ansible-cleaner]
    A -->|Delegates| F[ansible-hardener]
    A -->|Delegates| G[ansible-qa]
    A -->|Delegates| H[ansible-architect]
    A -->|Delegates| I[ansible-builder]

    B -->|Output: project_skill| A
    C -->|Output: design_document| A
    D -->|Output: implementation| A
    E -->|Output: refactor_report| A
    F -->|Output: hardening_report| A
    G -->|Output: qa_report| A
    H -->|Output: audit_report| A
    I -->|Output: execution_environment| A
```

**Delegation Rules**:
| Phase               | Sub-Agent            | Outputs                          | Gate Check                     |
|---------------------|----------------------|----------------------------------|--------------------------------|
| Discover            | `ansible-scout`      | `project_skill`, `inventory_summary` | `discovery_gate`               |
| Specify             | `ansible-specifier`  | `design_document`, `task_breakdown` | `design_gate`                  |
| Implement           | `ansible-implementer`| `implementation`, `verification_results` | None (depends on `design_gate`) |
| Clean               | `ansible-cleaner`    | `refactor_report`                | None                           |
| Harden              | `ansible-hardener`   | `hardening_report`               | None                           |
| Verify              | `ansible-qa`         | `qa_report`, `qa_verdict`        | `qa_verdict == 'READY FOR PHASE 6'` |
| Audit               | `ansible-architect`  | `audit_report`, `tracking_updates` | None                           |
| Reconcile           | `ansible-manager`    | `reconcile_report`               | None                           |

Sources: [ansible-manager-pipeline.yaml](./workflows/ansible-manager-pipeline.yaml#L16-L77), [agent.yaml](./agent.yaml#L18-L26)

---

## Evidence Verification: Gates and Reproducibility
The Orchestrator enforces **gates** to ensure that evidence from sub-agents is **valid, complete, and reproducible**. If evidence fails verification, the Orchestrator **routes back** to the responsible phase or escalates.

### Gate Workflow
```mermaid
flowchart TD
    A[Start] --> B[Discover: ansible-scout]
    B --> C{discovery_gate: Project Skill Exists?}
    C -->|No| B
    C -->|Yes| D[Specify: ansible-specifier]
    D --> E{design_gate: Design Document Complete?}
    E -->|No| D
    E -->|Yes| F[Implement: ansible-implementer]
    F --> G[Clean: ansible-cleaner]
    G --> H[Harden: ansible-hardener]
    H --> I[Verify: ansible-qa]
    I --> J{qa_verdict == 'READY FOR PHASE 6'?}
    J -->|No| I
    J -->|Yes| K[Audit: ansible-architect]
    K --> L[Reconcile: ansible-manager]
```

**Gate Conditions**:
| Gate               | Condition                                                                 | Action on Failure                          |
|--------------------|---------------------------------------------------------------------------|--------------------------------------------|
| `discovery_gate`   | `project_skill != 'missing'` and reflects the repository                | Re-delegate to `ansible-scout`             |
| `design_gate`      | `design_document != 'missing'` and criteria are testable                | Re-delegate to `ansible-specifier`         |
| `qa_verdict`       | `qa_verdict == 'READY FOR PHASE 6'`                                       | Re-delegate to `ansible-qa`                |

**Evidence Reproducibility**:
- The Orchestrator **reproduces gate evidence** (e.g., project skill, design document) to ensure it aligns with the repository.
- If evidence is **unreproducible**, the Orchestrator **escalates** to the user (e.g., "phase gate failed after one evidence-or-nothing re-delegation").

Sources: [ansible-manager-pipeline.yaml](./workflows/ansible-manager-pipeline.yaml#L20-L38), [agent.yaml](./agent.yaml#L43), [discovery-gate.md](./workflows/discovery-gate.md#L27-L35)

---

## Reconciliation: Final Report and State Synchronization
The Orchestrator **reconciles** all collected evidence at the end of the pipeline, presenting a **final report** that summarizes:
- What changed (e.g., new roles, playbooks, or variables).
- Phase-specific verification results (e.g., linting, idempotency checks).
- Compliance status (e.g., adherence to the 15 Ansible design patterns).
- Impact assessment (e.g., blast radius, dependency changes).
- Next steps (e.g., commit, rollback, or further review).

### Reconciliation Workflow
```mermaid
flowchart TD
    A[Collect Evidence] --> B[Reproduce Gate Evidence]
    B --> C[Validate Against Repository]
    C -->|Success| D[Generate Reconcile Report]
    C -->|Failure| E[Escalate to User]
    D --> F[Present Report: Changes, Verification, Compliance, Impact, Next Steps]
    F --> G[Commit Only on Explicit User Request]
```

**Reconciliation Rules**:
| Scenario                          | Action                                                                 |
|-----------------------------------|------------------------------------------------------------------------|
| Evidence reproducible             | Generate reconcile report and present to user                         |
| Evidence unreproducible           | Escalate to user with specific feedback                               |
| Stale project facts               | Route back to `discover` step to refresh project skill               |
| Unexpected phase findings         | Route back to the responsible phase                                   |

Sources: [ansible-manager-pipeline.yaml](./workflows/ansible-manager-pipeline.yaml#L73-L77), [agent.yaml](./agent.yaml#L43)

---
## Segregation of Duties: Role Conflicts and Handoffs
The Orchestrator enforces **strict segregation of duties** to prevent conflicts of interest. Sub-agents are assigned to **one or more roles** (e.g., `maker`, `checker`, `auditor`), and the Orchestrator ensures that **no single entity holds conflicting roles**.

### Role Assignments
| Sub-Agent            | Roles               | Permissions                          |
|----------------------|---------------------|--------------------------------------|
| `ansible-scout`      | `checker`           | `review`, `audit`, `execute`, `report` |
| `ansible-specifier`  | `maker`             | `create`, `submit`, `execute`         |
| `ansible-implementer`| `maker`             | `create`, `submit`, `execute`         |
| `ansible-cleaner`    | `maker`             | `create`, `submit`, `execute`         |
| `ansible-hardener`   | `maker`             | `create`, `submit`, `execute`         |
| `ansible-qa`         | `checker`           | `review`, `audit`, `execute`, `report` |
| `ansible-architect`  | `auditor`           | `audit`, `report`, `approve`           |
| `ansible-builder`   | `executor`          | `create`, `execute`, `submit`          |
| `ansible-manager`    | `orchestrator`      | `review`, `approve`, `submit`          |

**Conflict Matrix**:
| Role 1       | Role 2       | Conflict? | Reason                                  |
|--------------|--------------|-----------|-----------------------------------------|
| `orchestrator` | `maker`      | Yes       | Orchestrator cannot perform phase work  |
| `maker`       | `checker`    | Yes       | Maker cannot verify their own work      |
| `maker`       | `auditor`    | Yes       | Maker cannot audit their own work       |
| `executor`    | `checker`    | Yes       | Executor cannot verify their own builds |
| `executor`    | `auditor`    | Yes       | Executor cannot audit their own builds  |

**Handoff Approvals**:
| Action                     | Required Roles               | Approval Required? |
|----------------------------|------------------------------|--------------------|
| `design_approval`          | `maker`, `checker`           | Yes                |
| `phase_gate_advance`       | `orchestrator`, `maker`      | Yes                |
| `verification_signoff`     | `maker`, `checker`           | Yes                |
| `ee_build`                 | `executor`, `orchestrator`   | Yes                |

Sources: [agent.yaml](./agent.yaml#L85-L133)

---
## Error Handling and Escalation
The Orchestrator enforces **strict error handling** to ensure pipeline integrity. If a gate fails, a blocker is detected, or project facts become stale, the Orchestrator takes corrective action.

### Error Handling Rules
| Error Type                     | Action                                                                 |
|--------------------------------|------------------------------------------------------------------------|
| Gate failure                   | Return the card to the responsible phase with feedback; re-delegate once with an **evidence-or-nothing brief**; escalate on second failure |
| Blocker detected               | Pause all downstream cards, comment the blocker on the card, and resolve before proceeding |
| Stale project facts            | Route back to `discover` step to refresh the project skill           |
| Unexpected phase findings      | Route back to the responsible phase                                   |

**Escalation Triggers**:
- Confidence score below **0.7**.
- Error detected in sub-agent execution.
- **Phase gate failed after one evidence-or-nothing re-delegation**.
- **Sub-agent report suspected fabricated** (gate evidence unreproducible).
- **Destructive or mutation run requested outside an agreed dev container**.

Sources: [ansible-manager-pipeline.yaml](./workflows/ansible-manager-pipeline.yaml#L78-L82), [agent.yaml](./agent.yaml#L39-L44)

---
## Compliance and Auditing
The Orchestrator enforces **compliance** and **auditing** to ensure transparency and accountability. It logs all actions, decisions, and evidence for **retrospective analysis**.

### Audit Logging
| Log Type               | Retention Period | Contents                                                                 |
|------------------------|------------------|--------------------------------------------------------------------------|
| Prompts and Responses  | 1 year           | All prompts sent to sub-agents and their responses                     |
| Tool Calls             | 1 year           | All tool invocations (e.g., `ansible-lint`, `molecule`)                |
| Decision Pathways      | 1 year           | All decisions made by the Orchestrator (e.g., gate approvals, handoffs) |
| Model Version          | 1 year           | Version of the model used for each decision                            |
| Timestamps             | 1 year           | Timestamps for all actions and decisions                                |

**Compliance Features**:
- **Kill Switch**: Immediately halt all operations if a critical issue is detected.
- **Override Capability**: Allow manual intervention in edge cases (e.g., false positives).
- **Immutable Logs**: Ensure logs cannot be tampered with (configurable).

Sources: [agent.yaml](./agent.yaml#L47-L66)

---
## Next Steps
To deepen your understanding of the Orchestrator's role, explore the following pages:
- [The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect)
- [Sub-Agent Responsibilities: Scout, Specifier, Implementer, Cleaner, Hardener, QA, Architect, and Builder](8-sub-agent-responsibilities-scout-specifier-implementer-cleaner-hardener-qa-architect-and-builder)
- [Segregation of Duties: Roles, Conflicts, and Handoffs](9-segregation-of-duties-roles-conflicts-and-handoffs)
- [Structured Workflow: Steps, Gates, and Conditions in `ansible-manager-pipeline.yaml`](12-structured-workflow-steps-gates-and-conditions-in-ansible-manager-pipeline-yaml)