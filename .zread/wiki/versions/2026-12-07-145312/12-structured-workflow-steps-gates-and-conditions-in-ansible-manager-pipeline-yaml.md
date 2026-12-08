This document provides a **deterministic, evidence-gated** breakdown of the 6-phase pipeline defined in `ansible-manager-pipeline.yaml`, focusing on the **steps**, **gates**, **conditions**, and **cross-cutting rules** that govern workflow execution. It is designed for intermediate developers seeking to understand how the pipeline orchestrates sub-agents, enforces segregation of duties, and ensures reproducibility through structured validation.

---

## Pipeline Overview: A 6-Phase, 12-Step Workflow
The `ansible-manager-pipeline.yaml` defines a **discovery-gated** workflow with **6 core phases** (Scout, Specifier, Implementer, Cleaner, Hardener, QA, Architect) and **12 steps**, including **5 gates** that enforce human review and evidence verification. The pipeline is **linear by default**, with conditional branching for error handling, stale facts, or phase rollbacks.

### Workflow Phases and Steps
| **Phase**               | **Step ID**          | **Agent**               | **Purpose**                                                                                     | **Outputs**                          |
|--------------------------|----------------------|-------------------------|-------------------------------------------------------------------------------------------------|--------------------------------------|
| Discovery                | `discover`           | `ansible-scout`        | Inventory the target project, author the project-conventions skill, and recommend entry phase. | `project_skill`, `inventory_summary` |
| **Gate**                 | `discovery_gate`     | `ansible-manager`      | Verify the project skill exists, is non-empty, and reflects the repository.                   | `discovery_approved`                 |
| Design                   | `specify`            | `ansible-specifier`    | Translate requirements into role/playbook design, variable schema, and acceptance criteria.   | `design_document`, `task_breakdown`  |
| **Gate**                 | `design_gate`        | `ansible-manager`      | Validate design completeness, testability, and budget adherence.                               | `design_approved`                    |
| Task Delegation          | `distill_cards`      | `ansible-manager`      | Distill the task breakdown into Kanban cards for phase work delegation.                       | `cards`                              |
| Implementation           | `implement`          | `ansible-implementer`  | Write production Ansible code per the approved design.                                         | `implementation`, `verification_results` |
| Refactoring              | `clean`              | `ansible-cleaner`      | Refactor against the 15 patterns and modularity budgets.                                       | `refactor_report`                    |
| Hardening                | `harden`             | `ansible-hardener`     | Add pre-flight assertions, verify idempotency, and enforce security lint.                       | `hardening_report`                   |
| Verification             | `verify`             | `ansible-qa`           | Run the full verification suite from the project skill.                                       | `qa_report`, `qa_verdict`            |
| **Gate**                 | (Implicit)           | `ansible-manager`      | Verify QA verdict is `READY FOR PHASE 6`.                                                      | —                                    |
| Audit                    | `audit`              | `ansible-architect`    | Audit compliance against the 15 patterns, dependency direction, and blast radius.             | `audit_report`, `tracking_updates`   |
| Reconciliation           | `reconcile`          | `ansible-manager`      | Reproduce gate evidence, present reconcile report, and commit on explicit user request.       | `reconcile_report`                   |

**Key Insight**: The pipeline is **gated at critical junctions** (`discovery_gate`, `design_gate`, and the implicit QA gate) to ensure that **human review** and **evidence verification** occur before proceeding. Each gate is enforced by the `ansible-manager` agent, which acts as the **orchestrator** and **evidence verifier**.
Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L1-L85)

---

## Gate Mechanics: Conditions, Dependencies, and Evidence
Gates in the pipeline are **explicit steps** with **conditions** that must be satisfied for the workflow to proceed. They serve as **checkpoints** to validate the outputs of preceding steps and ensure alignment with project conventions.

### Gate Definitions
| **Gate ID**       | **Trigger Condition**                                                                 | **Dependency**               | **Evidence Requirement**                                                                                     | **Failure Action**                                                                                     |
|-------------------|--------------------------------------------------------------------------------------|------------------------------|-------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------|
| `discovery_gate`  | `${{ steps.discover.outputs.project_skill != 'missing' }}`                          | `discover`                   | The project skill must exist, be non-empty, and reflect the repository (human-reviewed).                  | Route back to `discover` with feedback; re-delegate once with an evidence-or-nothing brief.             |
| `design_gate`     | `${{ steps.specify.outputs.design_document != 'missing' }}`                          | `specify`                    | The design document must be complete, criteria testable, and budgets respected (human-reviewed).          | Return the card to the `specify` phase with specific feedback.                                           |
| Implicit QA Gate  | `${{ steps.verify.outputs.qa_verdict == 'READY FOR PHASE 6' }}`                     | `verify`                     | The QA verdict must explicitly approve the work for the final audit phase.                                | Pause downstream cards and escalate to the user.                                                       |
| Stale Facts Gate  | Triggered by any phase reporting contradictory conventions.                          | Any phase                    | The project skill must be refreshed via `ansible-scout`.                                                    | Route back to `discover` to refresh the project skill.                                                 |

**Architectural Note**: Gates are **not automatic**. They require **human review** (e.g., the `discovery_gate` cannot be mechanically verified for "reflects the repository"). The `ansible-manager` agent **orchestrates** the gate checks but **does not perform phase work** (per segregation of duties).
Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L20-L28), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L35-L42), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L70-L78), [workflows/discovery-gate.md](workflows/discovery-gate.md#L1-L40)

---

## Step Dependencies and Data Flow
The pipeline enforces a **strict linear dependency chain** with **no parallel execution** by default. Each step **depends on** the successful completion of its predecessor, and outputs are **passed explicitly** to downstream steps.

### Dependency Graph
```mermaid
graph TD
    A[discover] --> B[discovery_gate]
    B --> C[specify]
    C --> D[design_gate]
    D --> E[distill_cards]
    E --> F[implement]
    F --> G[clean]
    G --> H[harden]
    H --> I[verify]
    I --> J[audit]
    J --> K[reconcile]

    style B fill:#ff9999,stroke:#ff0000
    style D fill:#ff9999,stroke:#ff0000
    style I fill:#ff9999,stroke:#ff0000
```

**Red Nodes**: Gates (`discovery_gate`, `design_gate`, implicit QA gate) where **human review** is required.
**White Nodes**: Phase work steps where sub-agents perform their specialized tasks.

### Data Flow Between Steps
- **`discover` → `discovery_gate`**: Passes `project_skill`, `inventory_summary`, and `entry_phase_recommendation`.
- **`specify` → `design_gate`**: Passes `design_document`, `acceptance_criteria`, and `task_breakdown`.
- **`distill_cards` → `implement`**: Passes `cards` (Kanban-style task breakdown).
- **`implement` → `clean`**: Passes `implementation` and `verification_results`.
- **`clean` → `harden`**: Passes `refactor_report`.
- **`harden` → `verify`**: Passes `hardening_report`.
- **`verify` → `audit`**: Passes `qa_report` and `qa_verdict` (must be `READY FOR PHASE 6`).
- **`audit` → `reconcile`**: Passes `audit_report` and `tracking_updates`.

**Key Insight**: The pipeline is **data-driven**. Each step **consumes outputs** from its dependencies and **produces new artifacts** for downstream steps. This ensures **traceability** and **reproducibility**.
Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L15-L80)

---

## Error Handling: Gate Failures, Blockers, and Stale Facts
The pipeline defines **4 error-handling scenarios** to manage failures, blockers, and stale project facts. These scenarios ensure that **work is paused**, **feedback is provided**, and **corrective action** is taken before proceeding.

### Error Handling Matrix
| **Scenario**               | **Trigger**                                                                                     | **Action**                                                                                     | **Responsible Agent**       |
|----------------------------|-------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------|-----------------------------|
| Gate Failure               | A gate condition fails (e.g., `project_skill == 'missing'`).                                   | Return the card to the responsible phase with feedback; re-delegate once with evidence-or-nothing brief. | `ansible-manager`           |
| Blocker                    | A phase encounters a blocker (e.g., missing dependency, conflicting conventions).              | Pause all downstream cards, comment the blocker on the card, and resolve before proceeding.   | `ansible-manager`           |
| Stale Project Facts        | A phase reports conventions that contradict the repository.                                     | Route back to `discover` to refresh the project skill.                                         | `ansible-scout`             |
| Unexpected Phase Finding   | A later phase finds a problem from an earlier phase (e.g., `harden` finds a `specify` issue). | Route back to the earlier phase for correction.                                                | `ansible-manager`           |

**Architectural Note**: The **orchestrator (`ansible-manager`)** is responsible for **enforcing error handling** but **does not perform phase work**. This ensures **segregation of duties** and **evidence integrity**.
Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L82-L85)

---
## Cross-Cutting Rules: Delegation and Execution Environments
The pipeline includes **cross-cutting rules** that apply **globally** to all phases. These rules define **when and how** sub-agents are delegated and **how execution environments** are managed.

### Cross-Cutting Delegation Rules
| **Rule**                          | **Trigger**                                                                                     | **Action**                                                                                     | **Agent**               |
|-----------------------------------|-------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------|-------------------------|
| Execution Environment Work        | Any phase requires EE definitions, dependency files, or `ansible-builder` tasks.               | Delegate to `ansible-builder` (executor role) for EE work.                                     | `ansible-builder`       |
| Evidence Reproduction             | A gate requires evidence verification (e.g., `discovery_gate`).                                | The orchestrator reproduces the evidence and presents it for human review.                    | `ansible-manager`       |

**Key Insight**: The `ansible-builder` agent is **dynamically delegated** whenever execution environment work arises, ensuring **modularity** and **separation of concerns**.
Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L82-L85)

---
## Segregation of Duties in the Pipeline
The pipeline enforces **strict segregation of duties** to prevent **conflicts of interest** and ensure **evidence integrity**. Roles are assigned to agents based on their **responsibilities** and **permissions**.

### Role Assignments
| **Agent**               | **Role**       | **Permissions**                          | **Conflict Avoidance**                                                                                     |
|-------------------------|----------------|------------------------------------------|---------------------------------------------------------------------------------------------------------|
| `ansible-scout`         | checker        | `[review, audit, execute, report]`       | Cannot modify implementation files (checker role).                                                      |
| `ansible-specifier`     | maker          | `[create, submit, execute]`              | Cannot verify its own work (maker-checker conflict).                                                   |
| `ansible-implementer`   | maker          | `[create, submit, execute]`              | Cannot verify its own work (maker-checker conflict).                                                   |
| `ansible-cleaner`       | maker          | `[create, submit, execute]`              | Cannot verify its own work (maker-checker conflict).                                                   |
| `ansible-hardener`      | maker          | `[create, submit, execute]`              | Cannot verify its own work (maker-checker conflict).                                                   |
| `ansible-qa`            | checker        | `[review, audit, execute, report]`       | Cannot modify implementation files (checker role).                                                      |
| `ansible-architect`     | auditor        | `[audit, report, approve]`               | Cannot modify implementation files (auditor role).                                                      |
| `ansible-builder`       | executor       | `[create, execute, submit]`              | Cannot verify its own work (executor-checker conflict).                                                |
| `ansible-manager`       | orchestrator   | `[review, approve, submit]`              | Cannot perform phase work (orchestrator-maker conflict).                                                |

**Architectural Note**: The **orchestrator (`ansible-manager`)** is the **only agent** that can **approve gates** and **reconcile reports**, but it **never performs phase work**. This ensures **evidence integrity** and **prevents conflicts of interest**.
Sources: [agent.yaml](agent.yaml#L60-L100)

---
## Visualizing the Pipeline: A Mermaid Diagram
Below is a **comprehensive visualization** of the pipeline, including **steps**, **gates**, **dependencies**, and **error-handling paths**.

```mermaid
graph TD
    %% Steps
    A[discover\nansible-scout] --> B[discovery_gate\nansible-manager]
    B --> C[specify\nansible-specifier]
    C --> D[design_gate\nansible-manager]
    D --> E[distill_cards\nansible-manager]
    E --> F[implement\nansible-implementer]
    F --> G[clean\nansible-cleaner]
    G --> H[harden\nansible-hardener]
    H --> I[verify\nansible-qa]
    I --> J[audit\nansible-architect]
    J --> K[reconcile\nansible-manager]

    %% Gates
    style B fill:#ff9999,stroke:#ff0000
    style D fill:#ff9999,stroke:#ff0000
    style I fill:#ff9999,stroke:#ff0000

    %% Error Handling
    B -.->|Gate Failure| A
    D -.->|Gate Failure| C
    I -.->|Gate Failure| H
    F -.->|Blocker| E
    G -.->|Blocker| F
    H -.->|Blocker| G
    I -.->|Blocker| H
    J -.->|Blocker| I
    A -.->|Stale Facts| A
    C -.->|Unexpected Finding| B
    F -.->|Unexpected Finding| C
```

**Legend**:
- **Red Nodes**: Gates (require human review).
- **White Nodes**: Phase work steps.
- **Dashed Arrows**: Error-handling paths (e.g., gate failures, blockers, stale facts).

---
## Next Steps: Deepen Your Understanding
To further explore the pipeline and its components, consider the following resources:
- **[The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect)**: Learn how the pipeline orchestrates the 6 phases and their interactions.
- **[Role of the Orchestrator: Delegation, Evidence Verification, and Reconciliation](7-role-of-the-orchestrator-delegation-evidence-verification-and-reconciliation)**: Understand the responsibilities of the `ansible-manager` agent in detail.
- **[Discovery Gate: Narrative Workflow and Human Review](13-discovery-gate-narrative-workflow-and-human-review)**: Dive deeper into the first gate and its human review process.
- **[Error Handling: Gate Failures, Blockers, and Stale Project Facts](14-error-handling-gate-failures-blockers-and-stale-project-facts)**: Explore how the pipeline handles errors and edge cases.