This page details the **roles, responsibilities, and constraints** of each sub-agent in the **discovery-gated 6-phase pipeline** of the `ansible-manager` ecosystem. Each sub-agent operates within a **strict segregation of duties (SoD)** framework, ensuring **checker-maker-auditor-executor** isolation. The pipeline is structured to enforce **evidence-based verification**, **phase-gated progression**, and **human approval** at critical junctions.

---

## Pipeline Overview
The pipeline consists of **6 core phases** and **1 cross-cutting executor**, each handled by a dedicated sub-agent. Below is a **Mermaid diagram** illustrating the workflow and handoffs:

```mermaid
flowchart TD
    A[ansible-scout\nPhase 0: Discovery] -->|Project Skill| B[ansible-manager\nDiscovery Gate]
    B -->|Approved| C[ansible-specifier\nPhase 1: Design]
    C -->|Design Doc| B
    B -->|Approved| D[ansible-implementer\nPhase 2: Implementation]
    D -->|Code| E[ansible-cleaner\nPhase 3: Refactoring]
    E -->|Refactored Code| F[ansible-hardener\nPhase 4: Hardening]
    F -->|Hardened Code| G[ansible-qa\nPhase 5: Verification]
    G -->|QA Report| H[ansible-architect\nPhase 6: Audit]
    H -->|Audit Report| B
    B -->|Reconcile| I[ansible-manager\nFinal Report]
    
    J[ansible-builder\nCross-Cutting: EE] -->|EE Builds| B
    J -->|EE Verification| G
    
    style A fill:#f9f,stroke:#333
    style C fill:#bbf,stroke:#333
    style D fill:#bbf,stroke:#333
    style E fill:#bbf,stroke:#333
    style F fill:#bbf,stroke:#333
    style G fill:#f9f,stroke:#333
    style H fill:#9f9,stroke:#333
    style J fill:#ff9,stroke:#333
```

**Legend**:
- **Pink (checker)**: Read-only roles (`ansible-scout`, `ansible-qa`).
- **Blue (maker)**: Implementation roles (`ansible-specifier`, `ansible-implementer`, `ansible-cleaner`, `ansible-hardener`).
- **Green (auditor)**: Audit role (`ansible-architect`).
- **Orange (executor)**: Cross-cutting role (`ansible-builder`).

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L1-L85), [AGENTS.md](AGENTS.md#L1-L53), [DUTIES.md](DUTIES.md#L1-L43)

---

---

## Phase 0: Scout (Checker)
**Agent**: [`ansible-scout`](agents/ansible-scout/agent.yaml)
**Role**: **Checker** (read-only discovery).
**Purpose**: Inventories the Ansible project to **author the project-conventions skill**, which documents:
- Roles, playbooks, and inventory layout (`group_vars/`, `host_vars/`).
- Variable-scoping conventions (Tier 1/Tier 2).
- Tag and handler usage.
- Distro targets and supported platforms.
- Verification commands.

### Responsibilities
| **Allowed Actions** | **Prohibited Actions** |
|----------------------|-------------------------|
| Read all project files. | Write or refactor implementation code. |
| Run read-only commands (`ls`, `cat`, `git log`, `ansible --version`). | Modify anything besides the project skill. |
| Write/refresh the **project-conventions skill**. | Run mutating commands or playbooks. |
| Consult read-only tools (`ade_environment_info`, `ansible_content_best_practices`). | Commit or write outside the target project. |

### Handoffs
- **→ `ansible-manager`**: Reports inventory and recommends the **entry phase**.
- **← Any phase**: Re-discovery may be triggered if the repository contradicts recorded conventions.

### Compliance
- **Role**: `checker`.
- **Permissions**: `review`, `audit`, `execute`, `report`.
- **Conflicts**: Cannot hold `maker` role (strict enforcement).

Sources: [agents/ansible-scout/agent.yaml](agents/ansible-scout/agent.yaml#L1-L32), [agents/ansible-scout/DUTIES.md](agents/ansible-scout/DUTIES.md#L1-L25), [DUTIES.md](DUTIES.md#L1-L43)

---

---

## Phase 1: Specifier (Maker)
**Agent**: [`ansible-specifier`](agents/ansible-specifier/agent.yaml)
**Role**: **Maker** (design phase).
**Purpose**: Translates requirements into **role/playbook designs**, including:
- **Variable schemas** (Tier 1/Tier 2 scoping).
- **Gherkin-style acceptance criteria**.
- **Tag and handler plans**.
- **Data-driven firewall rules**.
- **Distro strategy**.
- **Determined task breakdown**.

### Responsibilities
| **Allowed Actions** | **Prohibited Actions** |
|----------------------|-------------------------|
| Read project files and the project skill. | Write implementation code (`tasks/*.yml`, `templates/*.j2`, etc.). |
| Write design documents and acceptance criteria. | Run playbooks or mutation commands. |
| Consult `ansible_content_best_practices` for upstream guidelines. | Commit or edit the project skill. |
| | Touch the kanban board. |

### Handoffs
- **→ `ansible-manager`**: Submits design and task breakdown for **human approval**.
- **← `ansible-manager`**: Gate failure returns with feedback (e.g., non-testable criteria, scoping violations).
- **→ `ansible-scout`**: If the project skill is stale or missing, design pauses until re-discovery.

### Compliance
- **Role**: `maker`.
- **Permissions**: `create`, `submit`, `execute`.
- **Conflicts**: Cannot hold `checker` role (strict enforcement).

Sources: [agents/ansible-specifier/agent.yaml](agents/ansible-specifier/agent.yaml#L1-L32), [agents/ansible-specifier/DUTIES.md](agents/ansible-specifier/DUTIES.md#L1-L25), [DUTIES.md](DUTIES.md#L1-L43)

---

---

## Phase 2: Implementer (Maker)
**Agent**: [`ansible-implementer`](agents/ansible-implementer/agent.yaml)
**Role**: **Maker** (write phase).
**Purpose**: Writes **production Ansible code** per the approved design, including:
- `tasks/*.yml` (Task Dispatcher Pattern).
- `defaults/main.yml` (overridable config).
- `vars/main.yml` (internal data).
- Templates, handlers, and distro-specific vars.
- **All 15 design patterns** (tags on every task, backup on every template, etc.).

### Responsibilities
| **Allowed Actions** | **Prohibited Actions** |
|----------------------|-------------------------|
| Read project files and the project skill. | Real mutation runs on the host. |
| Write/edit production Ansible files. | Commit or git mutations. |
| Run check-mode verification (`syntax-check`, `--tags assert --check`, `ansible-lint`). | Edit the design or other phases' work. |
| Consult `ansible_content_best_practices` and `ansible_ansible_lint`. | Write to the tracking board. |
| Read task cards (`trackboi` read tools). | Report gate results without evidence. |

### Handoffs
- **→ `ansible-cleaner`**: Verified, pattern-compliant implementation ready for refactoring.
- **← `ansible-manager`**: Gate failure returns with feedback; blockers pause the card.
- **→ `ansible-specifier`**: If the design is unimplementable, route back to Phase 1.

### Compliance
- **Role**: `maker`.
- **Permissions**: `create`, `submit`, `execute`.
- **Conflicts**: Cannot hold `checker` role (strict enforcement).

Sources: [agents/ansible-implementer/agent.yaml](agents/ansible-implementer/agent.yaml#L1-L32), [agents/ansible-implementer/DUTIES.md](agents/ansible-implementer/DUTIES.md#L1-L38), [DUTIES.md](DUTIES.md#L1-L43)

---

---

## Phase 3: Cleaner (Maker)
**Agent**: [`ansible-cleaner`](agents/ansible-cleaner/agent.yaml)
**Role**: **Maker** (refactor phase).
**Purpose**: Refactors Ansible code to **eliminate duplication** and enforce the **15 design patterns**, including:
- Fixing missing tags, backups, or hardcoded values.
- Removing dead handlers or dialect mixing.
- Ensuring **behavioral invariance** during refactoring.

### Responsibilities
| **Allowed Actions** | **Prohibited Actions** |
|----------------------|-------------------------|
| Read project files, the project skill, and the pattern catalog. | Behavior changes (refactoring only). |
| Write/edit production Ansible files to enforce patterns. | Real mutation runs on the host. |
| Run check-mode verification and `ansible-lint` (including `--fix`). | Commit or git mutations. |
| Read task cards (`trackboi` read tools). | Hardening work (reserved for Hardener). |
| | Write to the tracking board. |

### Handoffs
- **→ `ansible-hardener`**: Refactored, pattern-clean code ready for assertions and security.
- **← `ansible-manager`**: Gate failure or stale conventions return with feedback; route back to `ansible-scout` if needed.

### Compliance
- **Role**: `maker`.
- **Permissions**: `create`, `submit`, `execute`.
- **Conflicts**: Cannot hold `checker` role (strict enforcement).

Sources: [agents/ansible-cleaner/agent.yaml](agents/ansible-cleaner/agent.yaml#L1-L31), [agents/ansible-cleaner/DUTIES.md](agents/ansible-cleaner/DUTIES.md#L1-L34), [DUTIES.md](DUTIES.md#L1-L43)

---

---

## Phase 4: Hardener (Maker)
**Agent**: [`ansible-hardener`](agents/ansible-hardener/agent.yaml)
**Role**: **Maker** (assert-and-secure phase).
**Purpose**: Adds **fail-fast pre-flight assertions** and verifies:
- Platform compatibility.
- Package manager and init manager checks.
- Effective root permissions and identity variables.
- **Idempotency** (skip-if-present, force overrides).
- **Firewall data-drivenness** and layer boundaries.

### Responsibilities
| **Allowed Actions** | **Prohibited Actions** |
|----------------------|-------------------------|
| Read project files, the project skill, and layer documentation. | Real mutation runs on the host. |
| Write/edit assertion files (`tasks/assert.yml`), dispatcher gates, and idempotency overrides. | Commit or git mutations. |
| Run check-mode verification, lint, and read-only secret scans. | Refactoring (reserved for Cleaner). |
| Read task cards (`trackboi` read tools). | Write into paths owned by another layer. |
| | Leave hardcoded secrets in tasks. |
| | Write to the tracking board. |

### Handoffs
- **→ `ansible-qa`**: Hardened role ready for the full verification suite.
- **← `ansible-manager`**: Gate failure returns with feedback; cross-layer writes route back to the user.

### Compliance
- **Role**: `maker`.
- **Permissions**: `create`, `submit`, `execute`.
- **Conflicts**: Cannot hold `checker` role (strict enforcement).

Sources: [agents/ansible-hardener/agent.yaml](agents/ansible-hardener/agent.yaml#L1-L32), [agents/ansible-hardener/DUTIES.md](agents/ansible-hardener/DUTIES.md#L1-L34), [DUTIES.md](DUTIES.md#L1-L43)

---

---

## Phase 5: QA (Checker)
**Agent**: [`ansible-qa`](agents/ansible-qa/agent.yaml)
**Role**: **Checker** (verify phase).
**Purpose**: Runs the **full verification suite** from the project skill, including:
- `assert --check` (tag validation).
- `ansible-lint`.
- Syntax check.
- `--check --diff` (dry run).
- Molecule tests (per role with scenarios).
- Pre-commit hooks (where configured).

### Responsibilities
| **Allowed Actions** | **Prohibited Actions** |
|----------------------|-------------------------|
| Read all project files, diffs, the project skill, and test configuration. | Modify any file (including "fixes"). |
| Run verification suite (check-mode, lint, molecule, pre-commit). | Real mutation runs anywhere. |
| Use `git diff` and pre-commit to review changes. | Commit or skip undocumented checks. |
| Read task cards (`trackboi` read tools). | Write to the tracking board. |
| | Report unobserved passes. |

### Handoffs
- **→ `ansible-architect`**: Verified change marked **READY FOR PHASE 6**.
- **← `ansible-implementer` / `ansible-cleaner` / `ansible-hardener`**: **NEEDS FIXES** verdicts route back to the responsible phase.

### Compliance
- **Role**: `checker`.
- **Permissions**: `review`, `audit`, `execute`, `report`.
- **Conflicts**: Cannot hold `maker` role (strict enforcement).

Sources: [agents/ansible-qa/agent.yaml](agents/ansible-qa/agent.yaml#L1-L32), [agents/ansible-qa/DUTIES.md](agents/ansible-qa/DUTIES.md#L1-L34), [DUTIES.md](DUTIES.md#L1-L43)

---

---

## Phase 6: Architect (Auditor)
**Agent**: [`ansible-architect`](agents/ansible-architect/agent.yaml)
**Role**: **Auditor** (audit-and-govern phase).
**Purpose**: Audits the change against the **15 patterns** and:
- **Dependency direction** (roles don’t import from other roles’ internals).
- **Variable scoping** (Tier 1 unprefixed, Tier 2 role-prefixed).
- **Tag coverage**.
- **Firewall data-drivenness**.
- **Cross-role blast radius**.
- Updates tracking documents (e.g., `goals/`).

### Responsibilities
| **Allowed Actions** | **Prohibited Actions** |
|----------------------|-------------------------|
| Read all project files, the project skill, inventory, and tracking documents. | Refactor or fix findings. |
| Run read-only audit commands (`grep`, `wc -l`, `ansible-lint`, `--tags assert --check`). | Modify implementation files. |
| Write **only tracking documents** (`goals/` or equivalent). | Real mutation runs or commits. |
| Read task cards (`trackboi` read tools). | Write to the tracking board. |
| | Report a verdict without evidence. |

### Handoffs
- **→ `ansible-manager`**: **APPROVED** verdict + tracking updates for final reconcile report.
- **← Responsible maker phase**: **NEEDS FIXES** verdicts route back with exact file paths.

### Compliance
- **Role**: `auditor`.
- **Permissions**: `audit`, `report`, `approve`.
- **Conflicts**: Cannot hold `maker` role (strict enforcement).

Sources: [agents/ansible-architect/agent.yaml](agents/ansible-architect/agent.yaml#L1-L31), [agents/ansible-architect/DUTIES.md](agents/ansible-architect/DUTIES.md#L1-L34), [DUTIES.md](DUTIES.md#L1-L43)

---
---
## Cross-Cutting: Builder (Executor)
**Agent**: [`ansible-builder`](agents/ansible-builder/agent.yaml)
**Role**: **Executor** (execution environments).
**Purpose**: Authors, repairs, builds, and verifies **Ansible Execution Environments (EE)** using `ansible-builder`, including:
- `execution-environment.yml` (v3 definition).
- Dependency files (`requirements.yml`, `requirements.txt`, `bindep.txt`).
- Additional build files/steps.
- Image verification (`ansible --version`).

### Responsibilities
| **Allowed Actions** | **Prohibited Actions** |
|----------------------|-------------------------|
| Read EE definitions, dependency files, and the project skill. | Push images to a registry unless requested. |
| Write/edit EE files (`execution-environment.yml`, `requirements.yml`, etc.). | Mutate runs against the host. |
| Run `ansible-builder create/build` and in-image verification. | Commit or write outside the target project. |
| Load the `ansible-builder` skill and consult Context7. | Hand-edit `context/Containerfile`. |
| Read task cards (`trackboi` read tools). | Downgrade to v1/v2 syntax. |
| | Write to the tracking board. |

### Handoffs
- **→ `ansible-manager`**: Build report (definition changes, commands, exit codes, verification output).
- **← `ansible-scout`**: If EE conventions are undocumented, route through discovery first.
- **→ `ansible-qa`**: Built EE image may be handed to QA for verification via `ansible-navigator --ee true`.

### Compliance
- **Role**: `executor`.
- **Permissions**: `create`, `execute`, `submit`.
- **Conflicts**: Cannot hold `checker` role (strict enforcement).

Sources: [agents/ansible-builder/agent.yaml](agents/ansible-builder/agent.yaml#L1-L31), [agents/ansible-builder/DUTIES.md](agents/ansible-builder/DUTIES.md#L1-L36), [DUTIES.md](DUTIES.md#L1-L43)

---
---
## Segregation of Duties (SoD) Summary
The **strict SoD policy** ensures no single agent can **both produce and verify** work. Below is a **conflict matrix** and **role assignments**:

| **Role**       | **Agents**                                                                 | **Permissions**                          | **Conflicts**                          |
|----------------|----------------------------------------------------------------------------|------------------------------------------|----------------------------------------|
| **orchestrator** | `ansible-manager`                                                          | `review`, `approve`, `submit`            | Cannot hold `maker`.                  |
| **maker**      | `ansible-specifier`, `ansible-implementer`, `ansible-cleaner`, `ansible-hardener` | `create`, `submit`, `execute`            | Cannot hold `checker` or `auditor`.    |
| **checker**    | `ansible-scout`, `ansible-qa`                                             | `review`, `audit`, `execute`, `report`    | Cannot hold `maker` or `executor`.    |
| **auditor**    | `ansible-architect`                                                        | `audit`, `report`, `approve`             | Cannot hold `maker` or `executor`.    |
| **executor**   | `ansible-builder`                                                         | `create`, `execute`, `submit`            | Cannot hold `checker` or `auditor`.    |

### Critical Handoffs
| **Action**               | **Required Roles**                          | **Human Approval** |
|--------------------------|---------------------------------------------|--------------------|
| Design Approval          | `maker` (Specifier) + `checker` (Gate)      | Yes                |
| Phase Gate Advance       | `maker` + `orchestrator`                    | Yes                |
| Verification Signoff     | `maker` + `checker` (QA)                    | Yes                |
| EE Build                 | `executor` (Builder) + `orchestrator`       | Yes                |
| Commit                   | `orchestrator` (explicit user request)      | Yes                |

Sources: [DUTIES.md](DUTIES.md#L1-L43), [AGENTS.md](AGENTS.md#L1-L53)

---
---
## Task Card Protocol (Trackboi)
All sub-agents follow a **strict protocol** for task card interactions:
1. **Read the card**: Use `trackboi_get_card` (or embedded card body if tools are unavailable).
2. **Work**: Perform the assigned task **without modifying the card**.
3. **Report**: Submit evidence and findings **in the reply**, not on the board.
4. **Blockers**: Stop work immediately and report compactly.
5. **Evidence**: Every claim must include **verbatim output or exact file paths**.

**Key Rules**:
- Cards are **read-only** to sub-agents.
- The **orchestrator (`ansible-manager`)** owns all card writes.
- **Fabricated evidence** is grounds for discarding the entire report.

Sources: [agents/ansible-implementer/DUTIES.md](agents/ansible-implementer/DUTIES.md#L15-L38), [agents/ansible-cleaner/DUTIES.md](agents/ansible-cleaner/DUTIES.md#L20-L34), [agents/ansible-hardener/DUTIES.md](agents/ansible-hardener/DUTIES.md#L20-L34), [agents/ansible-qa/DUTIES.md](agents/ansible-qa/DUTIES.md#L20-L34), [agents/ansible-architect/DUTIES.md](agents/ansible-architect/DUTIES.md#L20-L34), [agents/ansible-builder/DUTIES.md](agents/ansible-builder/DUTIES.md#L20-L36)

---
---
## Next Steps
To deepen your understanding of the **ansible-manager** ecosystem, explore these related pages:
- **[The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect)**: Learn how the pipeline orchestrates work across phases.
- **[Role of the Orchestrator: Delegation, Evidence Verification, and Reconciliation](7-role-of-the-orchestrator-delegation-evidence-verification-and-reconciliation)**: Understand the orchestrator’s role in managing sub-agents.
- **[Segregation of Duties: Roles, Conflicts, and Handoffs](9-segregation-of-duties-roles-conflicts-and-handoffs)**: Dive deeper into the SoD framework and its enforcement.
- **[Structured Workflow: Steps, Gates, and Conditions in `ansible-manager-pipeline.yaml`](12-structured-workflow-steps-gates-and-conditions-in-ansible-manager-pipeline-yaml)**: Explore the workflow definition and its execution logic.