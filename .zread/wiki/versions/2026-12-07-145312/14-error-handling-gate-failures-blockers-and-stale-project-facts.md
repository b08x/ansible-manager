This page details the **error handling mechanisms** in the **ansible-manager pipeline**, focusing on **gate failures**, **blockers**, and **stale project facts**. These mechanisms ensure the pipeline remains deterministic, evidence-driven, and resilient to inconsistencies or contradictions in project conventions.

---

## Gate Failures: Evidence, Re-Delegation, and Escalation

### **Gate Failure Definition**
A **gate failure** occurs when a phase's output does not meet the criteria for advancement. This includes:
- **Missing or invalid artifacts** (e.g., `project_skill` not found, `design_document` incomplete).
- **Unreproducible evidence** (e.g., a sub-agent's claim cannot be verified by the orchestrator).
- **Contradictory conventions** (e.g., a phase reports conventions that conflict with the repository or the project skill).

### **Gate Failure Workflow**
The pipeline enforces a **two-strike policy** for gate failures:
1. **First Failure**: The orchestrator returns the card to the responsible phase with **specific feedback** and re-delegates the work with an **evidence-or-nothing brief**. The sub-agent must provide verifiable evidence (e.g., logs, diffs, or test results) to support its claims.
2. **Second Failure**: If the re-delegated work still fails to produce verifiable evidence, the route **stops**, and the issue is **escalated to the user** for resolution.

This ensures that **no unverified claims** propagate through the pipeline, maintaining the integrity of downstream phases.

**Example**:
If `ansible-specifier` produces a `design_document` that lacks testable acceptance criteria, the orchestrator rejects it and requests a revised version. If the revised version still fails, the card is escalated to the user.

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L78-L80)

---

### **Gate Failure Triggers by Phase**
| **Phase**               | **Gate**               | **Failure Trigger**                                                                                     | **Action**                                                                                     |
|-------------------------|------------------------|--------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------|
| Discovery               | `discovery_gate`       | `project_skill` is missing, invalid, or contradicts the repository.                                   | Route back to `ansible-scout` for re-discovery.                                               |
| Design                  | `design_gate`          | `design_document` is incomplete, criteria are untestable, or modularity budgets are violated.       | Return to `ansible-specifier` with feedback.                                                 |
| Implementation          | (Implicit)             | Verification results (`syntax-check`, `lint`, `--check --diff`) fail.                                  | Return to `ansible-implementer` for fixes.                                                    |
| Hardening               | (Implicit)             | `hardening_report` is missing or security lint fails.                                                   | Return to `ansible-hardener` with specific issues.                                            |
| Verification            | (Implicit)             | `qa_verdict` is not `READY FOR PHASE 6`.                                                               | Return to `ansible-qa` for re-testing.                                                        |
| Audit                   | (Implicit)             | `audit_report` reveals pattern violations or unresolved dependencies.                                  | Return to `ansible-architect` for corrections.                                                 |

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L20-L75)

---

## Blockers: Pausing Downstream Work

### **Blocker Definition**
A **blocker** is an issue that **prevents downstream phases from proceeding** until resolved. Blockers are **explicitly paused** to avoid cascading failures or incorrect assumptions.

### **Blocker Handling Workflow**
1. **Detection**: A phase (or the orchestrator) identifies a blocker (e.g., a missing dependency, a broken import, or a conflicting variable scope).
2. **Pause**: The orchestrator **pauses all downstream cards** and **comments the blocker** on the affected card.
3. **Resolution**: The blocker must be resolved **before any downstream work is delegated**. The orchestrator does not proceed until the blocker is cleared.

**Example**:
If `ansible-implementer` introduces a task that violates the **modularity budget** (e.g., a task file exceeds 100 lines), the orchestrator pauses downstream work (e.g., `ansible-cleaner`, `ansible-hardener`) until the issue is fixed.

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L81)

---

### **Common Blocker Types**
| **Blocker Type**               | **Description**                                                                                     | **Resolution Path**                                                                               |
|--------------------------------|-----------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------|
| **Missing Dependency**         | A role or playbook depends on a missing collection or module.                                      | Update `requirements.yml` or install the dependency.                                             |
| **Broken Import**              | A task file imports a non-existent file.                                                           | Fix the import path or create the missing file.                                                  |
| **Variable Scope Conflict**    | A variable violates **Tier 1/Tier 2 scoping rules** (e.g., a role-prefixed variable in `group_vars`). | Refactor the variable to comply with the project skill's scoping rules.                          |
| **Modularity Budget Violation**| A task file exceeds the **100-line limit** or **10-task limit**.                                   | Split the file into smaller, focused imports.                                                   |
| **Layer Boundary Violation**   | A phase writes to a path owned by another layer (e.g., Ansible modifies a Kubernetes manifest).    | Refactor to respect the project's **layer boundaries** as documented in the project skill.       |
| **Idempotency Guard Missing**  | A task lacks a `skip-if-present` guard or `*_force_install` override.                              | Add the guard and its override variable.                                                         |

Sources: [RULES.md](RULES.md#L10-L45), [DUTIES.md](DUTIES.md#L20-L30)

---

## Stale Project Facts: Re-Discovery and Reconciliation

### **Stale Project Facts Definition**
**Stale project facts** occur when the **project skill** (authored by `ansible-scout`) no longer reflects the current state of the repository. This can happen due to:
- **Repository drift** (e.g., new roles, playbooks, or inventory layouts added after the project skill was authored).
- **Contradictory reports** (e.g., a phase reports conventions that conflict with the project skill).
- **Manual changes** (e.g., a user modifies the repository without updating the project skill).

### **Stale Facts Handling Workflow**
1. **Detection**: A phase (or the orchestrator) detects that the project skill contradicts the repository (e.g., a role is missing from the skill's inventory).
2. **Re-Discovery**: The orchestrator **routes back to the `discover` step** and delegates to `ansible-scout` to **refresh the project skill**.
3. **Reconciliation**: The updated project skill is loaded, and the pipeline **re-evaluates all downstream phases** to ensure they align with the refreshed conventions.

**Example**:
If `ansible-implementer` reports that a role uses a variable scoping rule not documented in the project skill, the orchestrator triggers a re-discovery pass. `ansible-scout` updates the project skill, and the pipeline revalidates all subsequent work.

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L82), [workflows/discovery-gate.md](workflows/discovery-gate.md#L10-L20)

---

### **Stale Facts Triggers**
| **Trigger**                          | **Description**                                                                                     | **Action**                                                                                     |
|--------------------------------------|-----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------|
| **Contradictory Conventions**        | A phase reports conventions that conflict with the project skill.                                  | Route back to `discover` for re-discovery.                                                     |
| **Missing Artifacts**                | A role, playbook, or inventory file referenced in a phase is missing from the project skill.       | Route back to `discover` to update the skill.                                                 |
| **Graph Coverage Gaps**              | The project skill relies on **graph-derived facts** where coverage was partial or stale.           | Re-run `ansible-scout` with **source verification** for the affected areas.                     |
| **User Request**                     | The user explicitly requests a project inventory refresh.                                          | Delegate to `ansible-scout` for re-discovery.                                                  |

Sources: [workflows/discovery-gate.md](workflows/discovery-gate.md#L15-L25), [agents/ansible-scout/RULES.md](agents/ansible-scout/RULES.md#L10-L20)

---

## Error Handling in Hooks
The pipeline uses **hooks** to handle errors at the session level. The `on_error` hook (`hooks/scripts/on-error.sh`) is triggered when an error occurs during execution. Currently, it adopts a **fail-open** policy, allowing the session to continue while logging the error for review.

**Note**: The `on_error` hook is **non-blocking** and does not halt the pipeline. It is designed to **log errors** and **escalate** them to the orchestrator for further action.

Sources: [hooks/hooks.yaml](hooks/hooks.yaml#L7-L10), [hooks/scripts/on-error.sh](hooks/scripts/on-error.sh#L1-L5)

---

## Cross-Cutting Error Handling Principles

### **1. Evidence-Driven Verification**
- The orchestrator **must reproduce sub-agent evidence** before accepting it. Unverified claims are **never transcribed** onto tracking cards.
- Example: If `ansible-qa` reports a passing `qa_verdict`, the orchestrator re-runs the verification suite to confirm the result.

Sources: [RULES.md](RULES.md#L5-L10)

---

### **2. One File, One Owner**
- **Parallel delegations** must never touch the same file. If a blocker or conflict arises, the orchestrator **pauses downstream work** until the conflict is resolved.
- Example: If `ansible-implementer` and `ansible-cleaner` are both assigned to modify `roles/web/tasks/main.yml`, the orchestrator pauses one delegation until the other completes.

Sources: [RULES.md](RULES.md#L15-L20)

---
### **3. No Auto-Commit**
- The orchestrator **never auto-commits** changes. Commits are only performed on **explicit user request** after all gates have passed.
- Example: After the `reconcile` step, the orchestrator presents the `reconcile_report` and waits for the user to approve the commit.

Sources: [RULES.md](RULES.md#L25-L30), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L75-L77)

---
### **4. Check-Mode by Default**
- All verification is performed in **check-mode** (`--check`, `--diff`, `--syntax-check`) to ensure **destructive safety**.
- Example: `ansible-implementer` must verify its work with `--check --diff` before the orchestrator accepts the implementation.

Sources: [RULES.md](RULES.md#L40-L45)

---
### **5. Segregation of Duties**
- The orchestrator **never performs phase work**. Phase work is strictly delegated to sub-agents, and the orchestrator **only reviews, verifies, and reconciles**.
- Example: The orchestrator does not write Ansible code; it delegates to `ansible-implementer` and verifies the output.

Sources: [DUTIES.md](DUTIES.md#L10-L20), [agent.yaml](agent.yaml#L80-L120)

---
## Visualizing Error Handling Paths

### **Gate Failure Flow**
```mermaid
flowchart TD
    A[Phase Fails Gate] --> B[Return Card to Phase with Feedback]
    B --> C[Re-Delegate with Evidence-or-Nothing Brief]
    C --> D{Verifiable Evidence?}
    D -->|Yes| E[Advance Card]
    D -->|No| F[Stop Route, Escalate to User]
```

### **Blocker Flow**
```mermaid
flowchart TD
    A[Blocker Detected] --> B[Pause Downstream Cards]
    B --> C[Comment Blocker on Card]
    C --> D[Resolve Blocker]
    D --> E[Resume Downstream Work]
```

### **Stale Facts Flow**
```mermaid
flowchart TD
    A[Stale Facts Detected] --> B[Route to Discover Step]
    B --> C[Delegate to ansible-scout]
    C --> D[Refresh Project Skill]
    D --> E[Re-Evaluate Downstream Phases]
```

---
## Next Steps
To deepen your understanding of the pipeline's error handling:
- Explore the **Discovery Gate** workflow in [Discovery Gate: Narrative Workflow and Human Review](13-discovery-gate-narrative-workflow-and-human-review).
- Review the **pipeline structure** in [Structured Workflow: Steps, Gates, and Conditions in `ansible-manager-pipeline.yaml`](12-structured-workflow-steps-gates-and-conditions-in-ansible-manager-pipeline-yaml).
- Understand **sub-agent responsibilities** in [Sub-Agent Responsibilities: Scout, Specifier, Implementer, Cleaner, Hardener, QA, Architect, and Builder](8-sub-agent-responsibilities-scout-specifier-implementer-cleaner-hardener-qa-architect-and-builder).