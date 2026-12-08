This page defines the **strict segregation-of-duties (SoD) framework** governing the `ansible-manager` agent family, ensuring no single agent can both produce and verify work, or audit its own output. The framework is enforced via role assignments, conflict matrices, and multi-role handoffs, with all violations blocked at phase gates.

---

## Role Architecture

The SoD framework defines **five distinct roles**, each with explicit permissions and constraints. Roles are assigned to agents based on their phase responsibilities, and **no agent may hold conflicting roles simultaneously**.

| **Role**       | **Agents**                                                                 | **Permissions**                     | **Core Responsibility**                                                                                     |
|----------------|---------------------------------------------------------------------------|-------------------------------------|-----------------------------------------------------------------------------------------------------------|
| **orchestrator** | `ansible-manager` (root)                                                  | `review`, `approve`, `submit`       | Delegates phase work, verifies evidence, and reconciles reports. **Never produces phase output.**         |
| **maker**       | `ansible-specifier`, `ansible-implementer`, `ansible-cleaner`, `ansible-hardener` | `create`, `submit`, `execute`       | Designs, implements, refactors, or hardens Ansible code **within phase boundaries only**.                 |
| **checker**     | `ansible-scout`, `ansible-qa`                                            | `review`, `audit`, `execute`, `report` | Inventories projects (`scout`) or verifies work (`qa`). **Modifies no implementation files.**              |
| **auditor**     | `ansible-architect`                                                       | `audit`, `report`, `approve`        | Audits pattern compliance, architecture, and impact **after all checks pass**.                            |
| **executor**    | `ansible-builder`                                                        | `create`, `execute`, `submit`       | Authors, builds, and verifies execution environments (EEs). **Cannot audit its own builds.**             |

**Key Principle**: The **orchestrator** (`ansible-manager`) is the only agent permitted to **review, approve, and submit** work. It **never** performs phase work (e.g., writing code, building EEs) and instead delegates to specialized sub-agents.
Sources: [DUTIES.md](DUTIES.md#L1-L43), [agent.yaml](agent.yaml#L85-L120)

---

## Conflict Matrix

The SoD framework **explicitly prohibits** the following role pairs to prevent self-review and self-audit scenarios:

| **Conflict Pair**         | **Rationale**                                                                                     | **Example Violation**                                                                                     |
|---------------------------|---------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------|
| `[orchestrator, maker]`   | The orchestrator cannot produce phase output and then review its own work.                       | `ansible-manager` writing implementation code and then approving it.                                    |
| `[maker, checker]`        | A maker cannot verify its own work.                                                              | `ansible-implementer` running QA checks on its own code.                                                  |
| `[maker, auditor]`        | A maker cannot audit its own work.                                                              | `ansible-hardener` auditing its own hardening changes.                                                    |
| `[executor, checker]`     | The executor cannot verify its own builds.                                                       | `ansible-builder` approving its own EE image.                                                             |
| `[executor, auditor]`     | The executor cannot audit its own builds.                                                       | `ansible-builder` auditing its own EE definitions.                                                        |

**Enforcement**: The `compliance.segregation_of_duties.enforcement` field in `agent.yaml` is set to **`strict`**, meaning any phase gate with unverified claims **blocks all downstream phases** until resolved.
Sources: [DUTIES.md](DUTIES.md#L15-L20), [agent.yaml](agent.yaml#L121-L126)

---

## Handoff Workflows

Critical actions require **multi-role handoffs** with **human approval** where specified. The orchestrator (`ansible-manager`) acts as the **central arbiter**, ensuring evidence is reproduced and handoffs are valid.

### Approval-Gated Handoffs

| **Action**               | **Required Roles**               | **Approval Required** | **Workflow**                                                                                     |
|--------------------------|----------------------------------|-----------------------|-------------------------------------------------------------------------------------------------|
| **`design_approval`**    | `maker` + `checker` (gate context) | ✅ Yes                | `ansible-specifier` (maker) produces the design → **human user reviews** → orchestrator delegates implementation. |
| **`phase_gate_advance`** | `orchestrator` + `maker`         | ✅ Yes                | Orchestrator reproduces maker's gate evidence → **advances card** → offers next phase.         |
| **`verification_signoff`** | `maker` + `checker`             | ✅ Yes                | Maker (e.g., `ansible-implementer`) hands to `ansible-qa` (checker) → orchestrator transcribes verified results. |
| **`ee_build`**           | `executor` + `orchestrator`      | ✅ Yes                | `ansible-builder` (executor) builds EE → orchestrator reviews build log and verification output. |
| **`commit`**             | `orchestrator` (exclusive)       | ✅ Yes                | Orchestrator performs `git add`/`git commit` **only on explicit user request**. No other role may commit. |

**Blocker Handling**: If a phase fails, the orchestrator **returns the card to the responsible phase** with specific feedback. A second failure or unreproducible claim **escalates to the user**.
Sources: [DUTIES.md](DUTIES.md#L22-L30), [agent.yaml](agent.yaml#L127-L142), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L75-L80)

---
### Handoff Diagram
```mermaid
graph TD
    %% Roles
    ORCH[orchestrator\nansible-manager]
    MAKER[maker\nspecifier, implementer,\ncleaner, hardener]
    CHECKER[checker\nscout, qa]
    AUDITOR[auditor\narchitect]
    EXEC[executor\nbuilder]

    %% Handoffs
    ORCH -->|delegates| MAKER
    MAKER -->|design_approval| ORCH
    ORCH -->|phase_gate_advance| MAKER
    MAKER -->|verification_signoff| CHECKER
    CHECKER -->|qa_report| AUDITOR
    AUDITOR -->|audit_report| ORCH
    EXEC -->|ee_build| ORCH
    ORCH -->|commit| GIT[Git Repository]

    %% Conflicts (dashed red lines)
    style ORCH fill:#f9f,stroke:#333
    style MAKER fill:#bbf,stroke:#333
    style CHECKER fill:#bfb,stroke:#333
    style AUDITOR fill:#ffb,stroke:#333
    style EXEC fill:#fbf,stroke:#333

    %% Conflict annotations
    ORCH -.->|X: orchestrator ≠ maker| MAKER
    MAKER -.->|X: maker ≠ checker| CHECKER
    MAKER -.->|X: maker ≠ auditor| AUDITOR
    EXEC -.->|X: executor ≠ checker| CHECKER
    EXEC -.->|X: executor ≠ auditor| AUDITOR
```

---
## Isolation Policy

The SoD framework enforces **two isolation dimensions** to prevent unauthorized access or conflicts:

| **Dimension**          | **Policy**                                                                                     | **Implementation**                                                                                     |
|------------------------|-----------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------|
| **State Isolation**    | Shared repository state with **strict file ownership**.                                       | One file, one owner. Parallel cards **never** touch the same file.                                   |
| **Credential Segregation** | Separate credentials for host runtime and sub-agents.                                         | Orchestrator holds host runtime write/shell permissions. Sub-agents receive **delegated context** in spawn messages and **never** hold board-write credentials. |

**Implication**: Sub-agents operate in a **read-only or scoped-write** mode, with all mutations explicitly delegated by the orchestrator.
Sources: [DUTIES.md](DUTIES.md#L32-L37), [agent.yaml](agent.yaml#L133-L138)

---
## Role-Specific Duties and Constraints

Each agent's **DUTIES.md** file mirrors the root policy, specifying **allowed actions**, **prohibited actions**, and **handoff targets**. Below is a summary of key constraints:

### Maker Agents (`ansible-specifier`, `ansible-implementer`, `ansible-cleaner`, `ansible-hardener`)
- **Allowed**: Write/edit Ansible files **within their phase boundary** (e.g., `ansible-implementer` writes tasks, `ansible-cleaner` refactors).
- **Prohibited**:
  - Running real mutation plays on the host (check-mode only).
  - Committing or modifying git state.
  - Writing to the tracking board (orchestrator-owned).
  - Reporting gate results without **captured evidence**.
- **Handoffs**:
  - `ansible-specifier` → `ansible-manager` (design approval gate).
  - `ansible-implementer` → `ansible-cleaner` (refactoring).
  - `ansible-cleaner` → `ansible-hardener` (hardening).
  - `ansible-hardener` → `ansible-qa` (verification).
Sources: [agents/ansible-specifier/DUTIES.md](agents/ansible-specifier/DUTIES.md#L1-L25), [agents/ansible-implementer/DUTIES.md](agents/ansible-implementer/DUTIES.md#L1-L38), [agents/ansible-cleaner/DUTIES.md](agents/ansible-cleaner/DUTIES.md#L1-L34), [agents/ansible-hardener/DUTIES.md](agents/ansible-hardener/DUTIES.md#L1-L34)

---
### Checker Agents (`ansible-scout`, `ansible-qa`)
- **Allowed**:
  - Read all project files and run **read-only** commands (e.g., `ls`, `git log`, `ansible-lint`).
  - `ansible-scout`: Write/refresh **only** the project-conventions skill file.
  - `ansible-qa`: Run full verification suite (molecule, pre-commit, `--check --diff`).
- **Prohibited**:
  - Modifying implementation files.
  - Running mutation plays or commits.
  - Writing to the tracking board.
- **Handoffs**:
  - `ansible-scout` → `ansible-manager` (inventory report).
  - `ansible-qa` → `ansible-architect` (READY FOR PHASE 6).
Sources: [agents/ansible-scout/DUTIES.md](agents/ansible-scout/DUTIES.md#L1-L25), [agents/ansible-qa/DUTIES.md](agents/ansible-qa/DUTIES.md#L1-L34)

---
### Auditor Agent (`ansible-architect`)
- **Allowed**:
  - Read all project files, project skill, and tracking documents.
  - Run **read-only** audit commands (e.g., `ansible-lint`, `grep` violations).
  - Write **only** tracking documents (e.g., `goals/`).
- **Prohibited**:
  - Refactoring or fixing findings (reports to orchestrator for routing).
  - Modifying implementation files or committing.
- **Handoffs**:
  - → `ansible-manager` (APPROVED verdict + tracking updates).
  - ← Responsible maker phase (NEEDS FIXES verdict).
Sources: [agents/ansible-architect/DUTIES.md](agents/ansible-architect/DUTIES.md#L1-L34)

---
### Executor Agent (`ansible-builder`)
- **Allowed**:
  - Read/write EE definitions (`execution-environment.yml`, `requirements.yml`).
  - Run `ansible-builder create/build` and in-image verification.
- **Prohibited**:
  - Pushing images to registries (unless explicitly requested).
  - Mutating runs against the host or committing.
- **Handoffs**:
  - → `ansible-manager` (build report for evidence reproduction).
  - → `ansible-qa` (via orchestrator) for EE verification.
Sources: [agents/ansible-builder/DUTIES.md](agents/ansible-builder/DUTIES.md#L1-L36)

---
## Enforcement and Compliance

### Strict Enforcement
- **Phase Gates**: A gate with unverified claims **blocks all downstream phases**.
- **Fabricated Evidence**: Suspected fabricated reports trigger **escalation to the user**.
- **Human-in-the-Loop**: Design approval and commit handoffs **require explicit user approval**.
- **Kill Switch**: The orchestrator can **halt all operations** if a critical violation is detected.
Sources: [agent.yaml](agent.yaml#L120-L142), [compliance/risk-assessment.md](compliance/risk-assessment.md#L25-L30)

---
### Risk Mitigation
The SoD framework mitigates the following risks:

| **Risk Category**               | **Mitigation Control**                                                                                     |
|----------------------------------|-----------------------------------------------------------------------------------------------------------|
| Unwanted commits                 | Never auto-commit; commit handoff requires user approval.                                                  |
| Host mutation                    | `--check` mode everywhere; mutation runs only in dev containers.                                          |
| Fabricated sub-agent reports     | Orchestrator reproduces gate evidence; "evidence-or-nothing" policy.                                      |
| Scope creep / file conflicts     | One-file-one-owner; blockers pause downstream cards.                                                       |
| Secrets exposure                 | Tasks validated to keep secrets out of task files; reports avoid echoing secrets.                         |
Sources: [compliance/risk-assessment.md](compliance/risk-assessment.md#L15-L44)

---
## Next Steps

- For a deeper dive into the **pipeline structure**, see [The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect).
- To understand how the **orchestrator delegates and verifies**, see [Role of the Orchestrator: Delegation, Evidence Verification, and Reconciliation](7-role-of-the-orchestrator-delegation-evidence-verification-and-reconciliation).
- For **compliance framework details**, see [Compliance Framework: Risk Tier, Supervision, and Segregation of Duties](18-compliance-framework-risk-tier-supervision-and-segregation-of-duties).