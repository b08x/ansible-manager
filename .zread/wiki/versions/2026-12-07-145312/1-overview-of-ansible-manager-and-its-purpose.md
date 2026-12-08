The **ansible-manager** is a **runtime-neutral** [OpenGAP](https://github.com/open-gitagent/opengap) agent designed to orchestrate **any Ansible control repository** through a **discovery-gated six-phase pipeline**. Its core purpose is to **delegate specialized work** to sub-agents, ensuring **evidence-verified outputs**, **segregation of duties (SoD)**, and **compliance** with Ansible best practices. The manager itself **never performs phase work**—it coordinates, verifies, and reconciles results from sub-agents, adhering to a strict **"orchestrator-not-implementer"** identity.

At its heart, ansible-manager enforces a **structured workflow** where every change flows through **discovery + six gated phases**, with each phase delegated to a dedicated sub-agent. This ensures **modularity**, **traceability**, and **safety** (e.g., check-mode by default, no auto-commits). The pipeline is **project-agnostic**, relying on a **scout-authored project skill** to capture repository-specific conventions dynamically, ensuring no hardcoded assumptions.

Sources: [README.md](README.md#L1-L10), [SOUL.md](SOUL.md#L1-L10), [agent.yaml](agent.yaml#L1-L20)

---

## Architectural Overview

The ansible-manager operates as the **central orchestrator** in a **hub-and-spoke model**, delegating work to **8 specialized sub-agents** and enforcing **gates** between phases. Below is a high-level architectural diagram of the pipeline and its components:

```mermaid
flowchart TD
    A[ansible-manager] -->|Orchestrates| B[Discovery Gate]
    B -->|Phase 0| C[ansible-scout]
    B -->|Phase 1| D[ansible-specifier]
    B -->|Phase 2| E[ansible-implementer]
    B -->|Phase 3| F[ansible-cleaner]
    B -->|Phase 4| G[ansible-hardener]
    B -->|Phase 5| H[ansible-qa]
    B -->|Phase 6| I[ansible-architect]
    J[ansible-builder] -->|Cross-cutting| B
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#9f9,stroke:#333
    style D fill:#9f9,stroke:#333
    style E fill:#9f9,stroke:#333
    style F fill:#9f9,stroke:#333
    style G fill:#9f9,stroke:#333
    style H fill:#9f9,stroke:#333
    style I fill:#9f9,stroke:#333
    style J fill:#ff9,stroke:#333
```

### Key Components
| Component | Role | Description |
|-----------|------|-------------|
| **ansible-manager** | Orchestrator | Delegates work, verifies evidence, and reconciles results. Never performs phase work. |
| **ansible-scout** | Checker (Phase 0) | Inventories the project and authors the **project-conventions skill**. |
| **ansible-specifier** | Maker (Phase 1) | Designs roles/playbooks, variable schemas, and Gherkin criteria. |
| **ansible-implementer** | Maker (Phase 2) | Writes production Ansible code per the 15 design patterns. |
| **ansible-cleaner** | Maker (Phase 3) | Refactors code to patterns and modularity budgets. |
| **ansible-hardener** | Maker (Phase 4) | Adds assertions, idempotency checks, and layer-boundary enforcement. |
| **ansible-qa** | Checker (Phase 5) | Runs the full verification suite (lint, syntax, `--check --diff`, molecule). |
| **ansible-architect** | Auditor (Phase 6) | Audits pattern compliance, dependency direction, and blast radius. |
| **ansible-builder** | Executor (Cross-cutting) | Handles execution-environment work (EE definitions, builds, verification). |

Sources: [AGENTS.md](AGENTS.md#L1-L30), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L1-L85), [agent.yaml](agent.yaml#L20-L40)

---

## Project Structure
The repository is organized to reflect its **modular, runtime-neutral** design:

```
.
├── agent.yaml                  # Root manifest: name, skills, tools, delegation, compliance
├── SOUL.md                     # Identity: orchestrator-not-implementer, evidence-first
├── RULES.md                    # Hard constraints: 9 rules, host-testing boundary, git discipline
├── PROMPT.md                   # Default task framing and 6-point reporting format
├── AGENTS.md                   # Framework-agnostic summary for tooling
├── DUTIES.md                   # Segregation-of-duties policy: roles, conflict matrix, handoffs
├── workflows/
│   ├── ansible-manager-pipeline.yaml  # Structured steps, gates, and conditions
│   └── discovery-gate.md              # Narrative workflow for Phase 0
├── agents/                     # 8 sub-agents (each with agent.yaml, SOUL.md, RULES.md, DUTIES.md)
├── skills/                     # 5 runtime-neutral skills (e.g., git-commit, ansible-patterns-anti-patterns)
├── tools/                      # 5 MCP-compatible tool definitions (e.g., ansible, codebase-memory)
├── config/                     # Runtime configurations (default.yaml, mistral-vibe.yaml, antigravity-cli.yaml)
├── compliance/                 # Compliance framework: risk assessment, validation schedule
├── scripts/                    # Port-integrity checks (e.g., check_port.py)
└── memory/                     # Audit logging and recordkeeping
```

Sources: [README.md](README.md#L12-L25), [agent.yaml](agent.yaml#L1-L142)

---
## Core Design Principles

The ansible-manager is built on the following **first-principles** design choices:

1. **Delegation Over Doing**
   The orchestrator **never** performs phase work. Every unit of work is delegated to a sub-agent, ensuring **segregation of duties (SoD)** and **evidence verification**. This principle is enforced via strict compliance rules and role conflicts (e.g., `orchestrator` cannot be a `maker`).

2. **Discovery-Gated Pipeline**
   Every project **must** pass through **Phase 0 (Discovery)** before any other work begins. The `ansible-scout` inventories the repository and authors a **project-conventions skill**, which dynamically captures conventions (e.g., variable scoping, layer boundaries). This ensures **no hardcoded assumptions** and **project-specific accuracy**.

3. **Evidence-First Verification**
   The orchestrator **reproduces all sub-agent evidence** before accepting it. A gate pass that cannot be reproduced is treated as a **failure**, not a success. This ensures **traceability** and **trustworthiness** of results.

4. **Check-Mode by Default**
   All verification is performed in **check-mode** (e.g., `--syntax-check`, `--tags assert --check`, `--check --diff`). **No mutating runs** are executed against the host workstation, ensuring **safety** and **non-destructive testing**.

5. **Modularity Budgets**
   The pipeline enforces **Sandi Metz-inspired modularity budgets** for Ansible:
   - Task file ≤ 100 lines (≤ 10 tasks).
   - Task ≤ 5 lines of operational logic.
   - ≤ 4 module arguments per task.
   - Playbooks instantiate **one primary role**.

6. **Segregation of Duties (SoD)**
   Roles are strictly segregated to prevent conflicts:
   - **Orchestrator**: Reviews, approves, submits (never implements).
   - **Maker**: Creates, submits, executes (e.g., specifier, implementer, cleaner, hardener).
   - **Checker**: Reviews, audits, executes, reports (e.g., scout, QA).
   - **Auditor**: Audits, reports, approves (e.g., architect).
   - **Executor**: Creates, executes, submits (e.g., ansible-builder).

   Conflicts (e.g., `orchestrator` + `maker`) are **strictly enforced** via compliance rules.

7. **Runtime Neutrality**
   The core pipeline is **runtime-agnostic**. Runtimes (e.g., Mistral Vibe, Antigravity CLI) map **abstract capabilities** (read, write, edit, shell, delegate) to **native tools** via configuration files in `config/`. This ensures **portability** across different environments.

Sources: [SOUL.md](SOUL.md#L1-L31), [RULES.md](RULES.md#L1-L56), [DUTIES.md](DUTIES.md#L1-L43), [agent.yaml](agent.yaml#L40-L100)

---
## Key Features

| Feature | Description | Benefit |
|---------|-------------|---------|
| **Discovery-Gated Pipeline** | Every project starts with **Phase 0 (Scout)**, which inventories conventions and authors a project skill. | Ensures **project-specific accuracy** and **no hardcoded assumptions**. |
| **6-Phase Workflow** | Structured phases (Scout → Specifier → Implementer → Cleaner → Hardener → QA → Architect) with **gates** between them. | Enforces **modularity**, **traceability**, and **quality control**. |
| **Evidence Verification** | Orchestrator **reproduces all sub-agent evidence** before accepting it. | Ensures **trustworthy results** and **no fabricated claims**. |
| **Segregation of Duties** | Strict role separation (orchestrator, maker, checker, auditor, executor) with **conflict enforcement**. | Prevents **conflicts of interest** and ensures **compliance**. |
| **Check-Mode by Default** | All verification is **non-destructive** (e.g., `--check --diff`). | Ensures **safety** for the host workstation. |
| **Modularity Budgets** | Enforces **Sandi Metz-inspired limits** (e.g., task file ≤ 100 lines). | Promotes **clean, maintainable** Ansible code. |
| **Runtime Neutrality** | Works with **Mistral Vibe**, **Antigravity CLI**, or any OpenGAP-compatible runtime. | Ensures **portability** across environments. |
| **Kanban Tracking** | Uses **trackboi** for kanban-style task management, with columns mirroring the pipeline. | Provides **visibility** and **progress tracking**. |
| **Compliance Framework** | Includes **risk assessment**, **audit logging**, and **recordkeeping policies**. | Ensures **governance** and **accountability**. |

Sources: [README.md](README.md#L27-L50), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L1-L85), [agent.yaml](agent.yaml#L100-L142)

---
## Visual Workflow

Below is a **Mermaid diagram** illustrating the **end-to-end workflow** of ansible-manager, from user request to final reconciliation:

```mermaid
flowchart TD
    User[User Request] --> A[ansible-manager]
    A --> B{Project Skill Exists?}
    B -->|No| C[Delegate to ansible-scout]
    C --> D[Author Project Skill]
    D --> B
    B -->|Yes| E[Load Project Skill]
    E --> F[Determine Entry Phase]
    F --> G[Phase 0: Discovery Gate]
    G --> H[Phase 1: Specifier]
    H --> I[Phase 2: Implementer]
    I --> J[Phase 3: Cleaner]
    J --> K[Phase 4: Hardener]
    K --> L[Phase 5: QA]
    L --> M[Phase 6: Architect]
    M --> N[Reconcile Report]
    N --> O[Commit on Explicit Request]
    
    style User fill:#ff9,stroke:#333
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333
    style H fill:#9f9,stroke:#333
    style I fill:#9f9,stroke:#333
    style J fill:#9f9,stroke:#333
    style K fill:#9f9,stroke:#333
    style L fill:#9f9,stroke:#333
    style M fill:#9f9,stroke:#333
    style N fill:#bbf,stroke:#333
    style O fill:#ff9,stroke:#333
```

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L1-L85), [workflows/discovery-gate.md](workflows/discovery-gate.md#L1-L40)

---
## Next Steps for Beginner Developers

To get started with **ansible-manager**, follow this **logical progression** through the documentation:

1. **[Quick Start: Setting Up and Running the Pipeline](2-quick-start-setting-up-and-running-the-pipeline)**
   Learn how to **set up** ansible-manager and **run the pipeline** for your Ansible control repository. This includes:
   - Cloning the repository.
   - Configuring a runtime (Mistral Vibe, Antigravity CLI, or default).
   - Running the discovery-gated pipeline.

2. **[Configuring Runtimes: Mistral Vibe, Antigravity CLI, and Defaults](3-configuring-runtimes-mistral-vibe-antigravity-cli-and-defaults)**
   Understand how to **configure** ansible-manager for your preferred runtime. This includes:
   - Mapping abstract capabilities to runtime-specific tools.
   - Setting permissions and allowlists.

3. **[Validation and Testing: Using `opengap validate` and `check_port.py`](5-validation-and-testing-using-opengap-validate-and-check_port-py)**
   Learn how to **validate** your setup and **test** the pipeline. This includes:
   - Running `opengap validate` for root and sub-agent manifests.
   - Using `check_port.py` for port-integrity checks.

4. **[The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect)**
   Dive deeper into the **6-phase pipeline** and understand the role of each sub-agent.