This document details the **discovery-gated 6-phase pipeline** for the `ansible-manager` orchestrator, a structured workflow that ensures **evidence-verified progression** from project discovery to architectural audit. The pipeline is designed to **prevent convention drift**, enforce **segregation of duties**, and guarantee **reproducible outcomes** through mandatory gates and cross-agent validation.

---

## **Pipeline Overview**
The pipeline consists of **6 phases**, each executed by a specialized sub-agent, with a **discovery gate** at the entry point to ensure project conventions are accurately captured. The workflow is **linear but adaptive**, allowing re-entry into earlier phases if drift or inconsistencies are detected.

### **Mermaid Diagram: Pipeline Architecture**
```mermaid
flowchart TD
    A[Start: User Request] --> B[Discovery Gate\nansible-scout]
    B -->|Project Skill Exists| C[Phase 1: Specify\nansible-specifier]
    B -->|Project Skill Missing| B1[Re-Discover\nansible-scout]
    C --> D[Design Gate\nansible-manager]
    D -->|Approved| E[Phase 2: Implement\nansible-implementer]
    E --> F[Phase 3: Clean\nansible-cleaner]
    F --> G[Phase 4: Harden\nansible-hardener]
    G --> H[Phase 5: Verify\nansible-qa]
    H --> I[Phase 6: Audit\nansible-architect]
    I --> J[Reconcile\nansible-manager]
    J --> K[End: User Review & Commit]

    style B fill:#f9f,stroke:#333
    style D fill:#bbf,stroke:#333
    style H fill:#bbf,stroke:#333
```

**Key Characteristics**:
- **Discovery-Gated**: The pipeline **cannot proceed** without a valid `project skill` authored by `ansible-scout`.
- **Segregation of Duties**: Each phase is executed by a distinct agent with **non-overlapping roles** (e.g., `maker` vs. `checker`).
- **Evidence Verification**: Every gate requires **reproducible evidence** before advancing.
- **Cross-Cutting Support**: `ansible-builder` provides **execution environment (EE)** support across all phases.

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L1-L85), [AGENTS.md](AGENTS.md#L1-L53)

---

## **Phase 0: Discovery (ansible-scout)**
### **Purpose**
Inventories the target Ansible project to **author a project-conventions skill** (`.vibe/skills/<project>/SKILL.md` or runtime-specific path). This skill captures:
- Roles, playbooks, and inventory layout (`group_vars/`, `host_vars/`)
- Variable-scoping conventions (Tier 1/Tier 2)
- Tag and handler usage
- Distro targets and supported platforms
- Verification commands (e.g., `ansible-lint`, `molecule`)

### **Gate Conditions**
The **discovery gate** passes when:
1. The project skill exists at the agreed path with valid frontmatter.
2. The orchestrator has **read and summarized** the conventions to the user.
3. The user has **reviewed and approved** the inventory.

**Failure Modes**:
- The inventory contradicts the repository.
- Graph-derived facts were **not source-verified** where coverage was unknown.
- The user disagrees with a recorded convention.

**Resolution**: Re-run `ansible-scout` with specific feedback.

### **Outputs**
| Output | Description | Consumer |
|--------|-------------|----------|
| `project_skill` | Authored skill file | All downstream phases |
| `inventory_summary` | Project structure overview | Orchestrator |
| `entry_phase_recommendation` | Suggested starting phase | Orchestrator |

Sources: [workflows/discovery-gate.md](workflows/discovery-gate.md#L1-L40), [agents/ansible-scout/agent.yaml](agents/ansible-scout/agent.yaml#L1-L32)

---

## **Phase 1: Design (ansible-specifier)**
### **Purpose**
Translates the user request into a **role/playbook design** with:
- **Tier 1/Tier 2 variable schema** (aligned with project skill)
- **Tag and handler plans**
- **Data-driven firewall** (e.g., `firewalld` rules via variables)
- **Distro strategy** (platform-specific overrides)
- **Gherkin acceptance criteria** (testable scenarios)
- **Task breakdown** (distilled into kanban cards)

### **Gate Conditions**
The **design gate** passes when:
1. The design document is **complete** and **testable**.
2. The **modularity budget** (Sandi Metz rules) is respected.
3. The human user has **reviewed and approved** the design.

**Failure Modes**:
- Incomplete or untestable acceptance criteria.
- Budget violations (e.g., excessive role size).

**Resolution**: Return to `ansible-specifier` with feedback.

### **Outputs**
| Output | Description | Consumer |
|--------|-------------|----------|
| `design_document` | Full design specification | Orchestrator, Implementer |
| `acceptance_criteria` | Gherkin-style test cases | QA, Architect |
| `task_breakdown` | Kanban-ready task list | Orchestrator |

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L25-L32), [agents/ansible-specifier/agent.yaml](agents/ansible-specifier/agent.yaml#L1-L32)

---

## **Phase 2: Implementation (ansible-implementer)**
### **Purpose**
Writes **production Ansible code** per the approved design:
- **Task Dispatcher Pattern**: `tasks/*.yml` with clear separation of concerns.
- **Variable files**: `defaults/main.yml` (overridable), `vars/main.yml` (internal).
- **Templates**: With `backup: yes` for idempotency.
- **Handlers**: For service restarts and state changes.
- **Distro-specific vars**: Platform overrides (e.g., `vars/RedHat.yml`).

### **Verification**
- **Syntax check**: `ansible-lint`, `yamllint`.
- **Dry run**: `--check --diff`.
- **Assert mode**: `--tags assert --check`.

### **Outputs**
| Output | Description | Consumer |
|--------|-------------|----------|
| `implementation` | Written Ansible code | Cleaner, Hardener |
| `verification_results` | Lint/assert/dry-run logs | QA |

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L40-L47), [agents/ansible-implementer/agent.yaml](agents/ansible-implementer/agent.yaml#L1-L32)

---

## **Phase 3: Refactoring (ansible-cleaner)**
### **Purpose**
Refactors code to **eliminate violations** of the **15 Ansible design patterns**:
- **Missing tags**: Every task must have a tag.
- **Missing backups**: Templates must include `backup: yes`.
- **Hardcoded values**: Replace with variables.
- **Dead handlers**: Remove unused handlers.
- **Dialect mixing**: Enforce consistent YAML/Ansible style.

### **Outputs**
| Output | Description | Consumer |
|--------|-------------|----------|
| `refactor_report` | List of fixes applied | Hardener, QA |

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L48-L52), [agents/ansible-cleaner/agent.yaml](agents/ansible-cleaner/agent.yaml#L1-L31)

---

## **Phase 4: Hardening (ansible-hardener)**
### **Purpose**
Adds **fail-fast pre-flight assertions** and enforces security:
- **Pre-flight checks**: `tasks/assert.yml` for platform compatibility, permissions, etc.
- **Idempotency verification**: `skip-if-present` patterns.
- **Firewall co-location**: Ensure firewall rules are data-driven.
- **Layer boundaries**: Prevent roles from importing other roles' internals.
- **Security lint**: `ansible-lint --security`.

### **Outputs**
| Output | Description | Consumer |
|--------|-------------|----------|
| `hardening_report` | Security and idempotency fixes | QA |

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L53-L58), [agents/ansible-hardener/agent.yaml](agents/ansible-hardener/agent.yaml#L1-L32)

---

## **Phase 5: Verification (ansible-qa)**
### **Purpose**
Runs the **full verification suite** from the project skill:
- **Assert mode**: `--tags assert --check`.
- **Syntax check**: `ansible-lint`, `yamllint`.
- **Dry run**: `--check --diff`.
- **Molecule tests**: Per-role scenarios.
- **Pre-commit hooks**: If configured.

### **Gate Conditions**
The **verification gate** passes when:
1. All tests pass (`qa_verdict == 'READY FOR PHASE 6'`).
2. No **blockers** or **critical issues** remain.

**Failure Modes**:
- Test failures or lint errors.
- Unverified claims (e.g., fake test results).

**Resolution**: Return to the responsible phase (e.g., `ansible-implementer`).

### **Outputs**
| Output | Description | Consumer |
|--------|-------------|----------|
| `qa_report` | Full test results | Architect |
| `qa_verdict` | Pass/fail status | Orchestrator |

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L59-L66), [agents/ansible-qa/agent.yaml](agents/ansible-qa/agent.yaml#L1-L32)

---
---
## **Phase 6: Audit (ansible-architect)**
### **Purpose**
Audits the change against the **15 patterns** and architectural rules:
- **Dependency direction**: Roles must not import from other roles' internals.
- **Variable scoping**: Tier 1 (unprefixed), Tier 2 (role-prefixed).
- **Tag coverage**: Every task must be tagged.
- **Firewall data-drivenness**: Rules must use variables.
- **Blast radius**: Assess impact of changes.
- **Tracking documents**: Update if present (e.g., `MEMORY.md`).

### **Gate Conditions**
The **audit gate** passes when:
1. All **pattern compliance** checks pass.
2. The **blast radius** is acceptable.
3. The **tracking documents** are updated.

**Failure Modes**:
- Pattern violations (e.g., hardcoded values).
- Unacceptable blast radius (e.g., global variable changes).

**Resolution**: Return to the responsible phase (e.g., `ansible-cleaner`).

### **Outputs**
| Output | Description | Consumer |
|--------|-------------|----------|
| `audit_report` | Compliance and impact analysis | Orchestrator |
| `tracking_updates` | Updated tracking files | User |

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L67-L74), [agents/ansible-architect/agent.yaml](agents/ansible-architect/agent.yaml#L1-L31)

---
---
## **Reconciliation (ansible-manager)**
### **Purpose**
The orchestrator **reproduces all gate evidence** and presents:
- **Reconcile report**: What changed, phase, verification, compliance, impact, next steps.
- **Board state**: Kanban card statuses.
- **Commit readiness**: Only commits on **explicit user request**.

### **Outputs**
| Output | Description | Consumer |
|--------|-------------|----------|
| `reconcile_report` | Final summary | User |

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L75-L80), [agent.yaml](agent.yaml#L1-L142)

---
---
## **Cross-Cutting: Execution Environments (ansible-builder)**
### **Purpose**
Provides **on-demand EE support** for any phase:
- **EE definitions**: `execution-environment.yml` (v3).
- **Dependency files**: `requirements.yml`, `requirements.txt`, `bindep.txt`.
- **Build and verify**: `ansible-builder create`, `ansible-builder build`.

### **Delegation**
- Triggered when a phase requires EE work (e.g., `ansible-implementer` needs a custom EE).
- **Executor role**: `ansible-builder` builds; `ansible-qa` verifies.

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L81-L85), [agents/ansible-builder/agent.yaml](agents/ansible-builder/agent.yaml#L1-L31)

---
---
## **Error Handling and Edge Cases**
| Scenario | Action | Responsible Agent |
|----------|--------|-------------------|
| **Gate failure** | Return card to phase with feedback | Orchestrator |
| **Blocker detected** | Pause downstream cards, resolve blocker | Orchestrator |
| **Stale project facts** | Route back to `discover` | Orchestrator |
| **Unexpected phase finding** | Route back to responsible phase | Orchestrator |
| **Fabricated evidence** | Escalate to user after 1 re-delegation | Orchestrator |

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L75-L80)

---
---
## **Segregation of Duties in the Pipeline**
The pipeline enforces **strict role separation** to prevent conflicts of interest:

| Role | Agents | Permissions | Conflict Avoidance |
|------|--------|-------------|--------------------|
| **Orchestrator** | `ansible-manager` | Review, approve, submit | Never performs phase work |
| **Maker** | `ansible-specifier`, `ansible-implementer`, `ansible-cleaner`, `ansible-hardener` | Create, submit, execute | Cannot verify own work |
| **Checker** | `ansible-scout`, `ansible-qa` | Review, audit, execute, report | Cannot modify implementation |
| **Auditor** | `ansible-architect` | Audit, report, approve | Cannot produce phase output |
| **Executor** | `ansible-builder` | Create, execute, submit | Cannot audit own builds |

**Handoff Workflows**:
- **Design approval**: `maker` (specifier) → `checker` (orchestrator) → **human review**.
- **Phase gate advance**: `orchestrator` reproduces evidence → advances card.
- **Verification signoff**: `maker` → `checker` (QA) → `orchestrator` transcribes.
- **EE build**: `executor` (builder) → `orchestrator` reviews logs.

Sources: [DUTIES.md](DUTIES.md#L1-L43), [agent.yaml](agent.yaml#L80-L120)

---
---
## **Visual: Role Interaction Diagram**
```mermaid
classDiagram
    class Orchestrator {
        +review()
        +approve()
        +delegate()
    }
    class Maker {
        +create()
        +submit()
        +execute()
    }
    class Checker {
        +review()
        +audit()
        +report()
    }
    class Auditor {
        +audit()
        +approve()
    }
    class Executor {
        +create()
        +execute()
        +submit()
    }

    Orchestrator --> Maker : Delegates
    Orchestrator --> Checker : Validates
    Orchestrator --> Auditor : Final Review
    Orchestrator --> Executor : EE Support
    Maker --> Checker : Handoff
    Checker --> Auditor : Evidence
```

---
---
## **Next Steps**
To deepen your understanding of the pipeline:
1. **Orchestrator Role**: Learn how the orchestrator manages delegation and evidence verification in [Role of the Orchestrator: Delegation, Evidence Verification, and Reconciliation](7-role-of-the-orchestrator-delegation-evidence-verification-and-reconciliation).
2. **Sub-Agent Details**: Explore the responsibilities of each sub-agent in [Sub-Agent Responsibilities: Scout, Specifier, Implementer, Cleaner, Hardener, QA, Architect, and Builder](8-sub-agent-responsibilities-scout-specifier-implementer-cleaner-hardener-qa-architect-and-builder).
3. **Workflow Structure**: Review the structured workflow definition in [Structured Workflow: Steps, Gates, and Conditions in `ansible-manager-pipeline.yaml`](12-structured-workflow-steps-gates-and-conditions-in-ansible-manager-pipeline-yaml).
4. **Discovery Gate**: Understand the human review process in [Discovery Gate: Narrative Workflow and Human Review](13-discovery-gate-narrative-workflow-and-human-review).