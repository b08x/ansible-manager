This page establishes the **non-negotiable safety boundary** for all Ansible operations in the `ansible-manager` pipeline: **check-mode is the default execution mode** for any command that could mutate host state. This principle protects host workstations from unintended changes while enabling full verification of playbooks, roles, and assertions before any real mutation is permitted.

---

## Core Principle: Check-Mode as the Default
The pipeline enforces a **read-only-first** approach for all Ansible operations. Every phase that interacts with Ansible code—**Implementer**, **Hardener**, **QA**, and **Architect**—must use check-mode commands to validate behavior before any real execution is considered. This ensures that:
- **No host mutation occurs without explicit approval** (user request + dev container/remote target).
- **All verification is reproducible** (evidence is captured and verified by the orchestrator).
- **Destructive operations are gated** (phase gates + commit handoff).

**Key Rule**:
> *"Never run a mutating (non-check) `ansible-playbook` against the host workstation. Testing that must execute real mutations goes through a dev container or an explicitly agreed throwaway target — never the host."*
Sources: [RULES.md](RULES.md#L30-L32)

---

## Safety Boundary Architecture
The safety boundary is enforced through **three layers**:
1. **Capability Permissions** (Runtime-Level)
2. **Phase-Specific Duties** (Agent-Level)
3. **Explicit Deny Rules** (Orchestrator-Level)

### 1. Capability Permissions (Runtime-Level)
The `default.yaml` configuration defines **abstract capabilities** for all runtimes (Mistral Vibe, Antigravity CLI). The `shell` capability—used for executing Ansible commands—is **explicitly set to `ask`**, meaning any shell command requires approval before execution. This ensures that even if a sub-agent attempts to run a mutating command, the runtime will block it unless explicitly allowed.

```yaml
capability_permissions:
  shell: ask        # execution allowlisted: ansible*-lint, check-mode commands, git read ops
```
Sources: [config/default.yaml](config/default.yaml#L20-L27)

#### Runtime-Specific Enforcement
- **Mistral Vibe**: The `bash` tool (mapped to `shell`) has an **allowlist** that explicitly permits check-mode commands:
  ```yaml
  allowlist:
    - ansible-playbook
    - ansible-lint
    - ansible
    - molecule
    - pre-commit
  ```
  However, **all `bash` commands default to `ask` permission**, ensuring no silent mutations.
  Sources: [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L30-L50)

- **Antigravity CLI**: The `run_command` tool (mapped to `shell`) has **explicit allow/deny rules**:
  - **Allowed**: Check-mode commands (e.g., `--syntax-check`, `--check --diff`, `--tags assert --check`).
  - **Denied**: Real mutation runs (e.g., `ansible-playbook` without `--check`).
  ```yaml
  allow:
    - command(regex:ansible-playbook .* --syntax-check)
    - command(regex:ansible-playbook .* --check.*)
    - command(regex:ansible-playbook .* --tags assert --check)
  deny:
    - command(regex:ansible-playbook *((?!--check.*).*)$)   # real mutation runs — never on the host
  ```
  Sources: [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L40-L60)

---

### 2. Phase-Specific Duties (Agent-Level)
Each phase agent has **explicitly defined duties** that reinforce the check-mode boundary. The following table summarizes the allowed and prohibited actions for each phase:

| **Phase**            | **Agent**               | **Allowed Actions**                                                                                     | **Prohibited Actions**                                                                                     | **Safety Role** |
|-----------------------|-------------------------|--------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------|-----------------|
| **Implementer**       | `ansible-implementer`   | Write/edit Ansible files, run check-mode verification (`syntax-check`, `--tags assert --check`, `ansible-lint`) | Real mutation runs on the host, commits, git mutations, editing the design                              | `maker`         |
| **Hardener**          | `ansible-hardener`      | Write/edit assertion files, run check-mode verification, lint, read-only secret scans                  | Real mutation runs on the host, commits, git mutations, refactoring (Cleaner's phase)                   | `maker`         |
| **QA**                | `ansible-qa`            | Run verification suite (`--check --diff`, `ansible-lint`, `molecule`, `pre-commit`, `yamllint`)       | Modifying any file, real mutation runs, commits, skipping checks                                          | `checker`       |
| **Architect**         | `ansible-architect`     | Audit changes, assess blast radius, update tracking documents                                           | Real mutation runs, commits, git mutations                                                                | `checker`       |

Sources:
- [agents/ansible-implementer/DUTIES.md](agents/ansible-implementer/DUTIES.md#L1-L38)
- [agents/ansible-hardener/DUTIES.md](agents/ansible-hardener/DUTIES.md#L1-L34)
- [agents/ansible-qa/DUTIES.md](agents/ansible-qa/DUTIES.md#L1-L34)

#### Key Observations:
- **Implementer and Hardener** (`maker` roles) are **explicitly prohibited** from running real mutation commands on the host.
- **QA and Architect** (`checker` roles) are **read-only** and **never modify files**.
- All phases **must use check-mode commands** for verification.

---

### 3. Explicit Deny Rules (Orchestrator-Level)
The orchestrator enforces **hard rules** that apply across all phases:
1. **Never run a mutating `ansible-playbook` against the host workstation**.
   - Real mutations require a **dev container or remote target**.
2. **All verification is check-mode by default**:
   - `--syntax-check`
   - `--tags assert --check`
   - `ansible-playbook --check --diff`
   - `ansible-lint`
   - `molecule`
   - `pre-commit`
3. **Destructive delegations** (Implementer, Cleaner, Hardener, Builder) **stay behind phase gates** and the **commit approval handoff**.
   Sources: [RULES.md](RULES.md#L30-L40)

---

## Check-Mode Command Catalog
The following table lists the **approved check-mode commands** and their purposes:

| **Command**                          | **Purpose**                                                                                     | **Phase Usage**               |
|--------------------------------------|-------------------------------------------------------------------------------------------------|--------------------------------|
| `ansible-playbook --syntax-check`    | Validate YAML syntax and playbook structure.                                                   | Implementer, Hardener, QA      |
| `ansible-playbook --tags assert --check` | Run assertion tasks in check-mode (no mutations).                                              | Implementer, Hardener, QA      |
| `ansible-playbook --check --diff`    | Dry-run playbook execution with diff output (shows what *would* change).                      | QA, Architect                  |
| `ansible-lint`                       | Lint playbooks/roles for best practices and anti-patterns.                                     | Implementer, Hardener, QA      |
| `molecule`                           | Run role tests in isolated environments (check-mode by default).                              | QA                             |
| `pre-commit`                         | Run pre-commit hooks (e.g., `ansible-lint`, `yamllint`, `shellcheck`).                         | QA, Architect                  |
| `yamllint`                           | Lint YAML files for syntax and style.                                                          | QA                             |
| `shellcheck`                         | Lint shell scripts for errors and best practices.                                              | QA                             |

Sources:
- [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L30-L50)
- [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L40-L60)
- [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L45-L60)

---

## Workflow Integration
The **6-phase pipeline** embeds check-mode verification at every critical junction:

1. **Implementer Phase**:
   - Writes production Ansible code.
   - **Verifies with**: `syntax-check`, `--tags assert --check`, `ansible-lint`.
   - **Handoff**: Only check-mode-verified code proceeds to Cleaner.
     Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L45-L48)

2. **Hardener Phase**:
   - Adds pre-flight assertions (`tasks/assert.yml`).
   - **Verifies with**: Idempotency checks, `--check --diff`, security lint.
   - **Handoff**: Hardened code must pass check-mode verification.
     Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L55-L58)

3. **QA Phase**:
   - Runs the **full verification suite**:
     - `assert --check`
     - `syntax-check`
     - `ansible-lint`
     - `--check --diff`
     - `molecule`
     - `pre-commit`
   - **Handoff**: Only code that passes all checks proceeds to Architect.
     Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L60-L65)

4. **Architect Phase**:
   - Audits changes against the **15 Ansible patterns**.
   - **Verifies with**: Check-mode evidence from QA.
   - **Handoff**: Reconciles evidence and presents the final report.
     Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L66-L75)

---

## Mermaid Diagram: Check-Mode Safety Flow
```mermaid
flowchart TD
    A[Start: Request] --> B[Discovery Gate]
    B --> C[Specifier: Design]
    C --> D[Implementer: Write Code]
    D -->|Check-Mode Verification| E[Cleaner: Refactor]
    E --> F[Hardener: Add Assertions]
    F -->|Check-Mode Verification| G[QA: Full Verification Suite]
    G -->|Check-Mode Evidence| H[Architect: Audit]
    H --> I[Reconcile: Report & Commit Handoff]
    
    D -.->|Prohibited: Real Mutations| J[Blocked]
    F -.->|Prohibited: Real Mutations| J
    G -.->|Prohibited: File Modifications| J
    
    subgraph Safety Boundary
        D1[Implementer: --syntax-check, --tags assert --check]
        F1[Hardener: --check --diff, ansible-lint]
        G1[QA: molecule, pre-commit, yamllint]
    end
    
    style J fill:#ff4444,stroke:#ff0000,color:#fff
    style Safety Boundary fill:#f9f,stroke:#333
```

---

## Compliance and Enforcement
### Segregation of Duties
- **Maker Roles** (Implementer, Hardener, Cleaner, Builder):
  - **Prohibited** from running real mutations on the host.
  - **Must use check-mode** for all verification.
  - **Destructive safety**: Marked as `safety: destructive` in their profiles, but **gated by phase boundaries**.
    Sources:
    - [agents/ansible-implementer/agent.yaml](agents/ansible-implementer/agent.yaml#L28-L32)
    - [agents/ansible-hardener/agent.yaml](agents/ansible-hardener/agent.yaml#L28-L32)

- **Checker Roles** (QA, Architect):
  - **Read-only**: Never modify files.
  - **Verify evidence**: Reproduce check-mode results before accepting claims.
    Sources:
    - [agents/ansible-qa/agent.yaml](agents/ansible-qa/agent.yaml#L25-L32)
    - [agents/ansible-architect/agent.yaml](agents/ansible-architect/agent.yaml#L25-L32)

### Error Handling
If a sub-agent violates the check-mode boundary:
1. The orchestrator **rejects the evidence** and routes the card back to the responsible phase.
2. A **second violation** stops the route and escalates to the user.
   Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L78-L82)

---

## Practical Examples
### Example 1: Implementer Phase
**Allowed**:
```bash
ansible-playbook playbook.yml --syntax-check
ansible-playbook playbook.yml --tags assert --check
ansible-lint roles/my_role/
```
**Prohibited**:
```bash
ansible-playbook playbook.yml  # Real mutation run
```
Sources: [agents/ansible-implementer/DUTIES.md](agents/ansible-implementer/DUTIES.md#L7-L9)

---

### Example 2: QA Phase
**Allowed**:
```bash
ansible-playbook playbook.yml --check --diff
molecule test -s default
pre-commit run --all-files
```
**Prohibited**:
```bash
ansible-playbook playbook.yml  # Real mutation run
git commit -m "fix"           # Commits are orchestrator-only
```
Sources: [agents/ansible-qa/DUTIES.md](agents/ansible-qa/DUTIES.md#L7-L10)

---
### Example 3: Hardener Phase
**Allowed**:
```bash
ansible-playbook playbook.yml --tags assert --check
ansible-lint roles/my_role/
```
**Prohibited**:
```bash
ansible-playbook playbook.yml  # Real mutation run
```
Sources: [agents/ansible-hardener/DUTIES.md](agents/ansible-hardener/DUTIES.md#L7-L9)

---
## Next Steps
To deepen your understanding of how check-mode integrates with the broader pipeline:
- Explore the **6-phase pipeline structure**: [The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect)
- Review **phase-specific responsibilities**: [Sub-Agent Responsibilities: Scout, Specifier, Implementer, Cleaner, Hardener, QA, Architect, and Builder](8-sub-agent-responsibilities-scout-specifier-implementer-cleaner-hardener-qa-architect-and-builder)
- Understand **verification workflows**: [Validation and Testing: Using `opengap validate` and `check_port.py`](5-validation-and-testing-using-opengap-validate-and-check_port-py)