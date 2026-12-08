The **Discovery Gate** is the first and only human-mandated decision point in the ansible-manager pipeline. It ensures that the **project-conventions skill**—a machine-readable inventory of the target Ansible repository's structure, conventions, and constraints—accurately reflects the repository's current state before any downstream work begins. This gate is non-negotiable because the orchestrator cannot mechanically verify the judgment call of whether the skill "reflects the repository." This document details its purpose, workflow, and criteria for passage or failure.

---

## Purpose and Strategic Importance

The Discovery Gate exists to **prevent the propagation of stale or invented conventions** through the pipeline. Every subsequent phase—Specifier, Implementer, Cleaner, Hardener, QA, and Architect—relies on the project skill for:
- **Repository layout** (roles, playbooks, inventory structure)
- **Variable scoping rules** (Tier 1/Tier 2, prefixes, distro-specific vars)
- **Conventions** (tag usage, handler patterns, assert discipline)
- **Verification commands** (lint, syntax-check, molecule, pre-commit)
- **Layer boundaries** (Ansible-owned vs. other layers, `$HOME`-write rules)

A single incorrect or outdated fact in the project skill can cascade into **confidently wrong** decisions across all phases, leading to costly rework. Discovery is cheap; unwinding a wrong-first-project-skill is not.

**Architectural Position**:
The gate is the **first step** in the pipeline and acts as a **prerequisite** for all other phases. It is the only gate where the orchestrator **cannot** reproduce evidence mechanically, as the final judgment ("reflects the repository") is a human decision.

```mermaid
graph TD
    A[Start: New Project or Stale Facts] --> B{Project Skill Exists?}
    B -->|No| C[Delegate to ansible-scout]
    B -->|Yes| D[Load Project Skill]
    C --> E[Scout Inventories Repository]
    E --> F[Author/Refresh Project Skill]
    F --> G[Report: Skill Path, Summary, Conventions, Gaps, Recommendation]
    G --> H[Discovery Gate: Human Review]
    H -->|Approved| I[Proceed to Phase 1: Specifier]
    H -->|Rejected| J[Re-run Scout with Feedback]
    D --> H
    J --> E
```

Sources: [workflows/discovery-gate.md](workflows/discovery-gate.md#L1-L40), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L14-L25)

---

## When the Gate Runs

The Discovery Gate is triggered in the following scenarios:
1. **First piece of work in a project**: No prior project skill exists.
2. **Project skill is missing**: The expected skill file is absent.
3. **Contradictory conventions detected**: Any phase reports that the project skill no longer matches the repository (stale project facts).
4. **Explicit user request**: The user asks for a project inventory.

**Key Insight**:
The gate is **re-entrant**. If any phase detects drift (e.g., the repository structure changes mid-pipeline), the workflow routes back to the Discovery Gate for re-validation.

Sources: [workflows/discovery-gate.md](workflows/discovery-gate.md#L6-L10), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L14-L25)

---

## The Narrative Workflow

### Step 1: Check for the Project Skill
The orchestrator first checks for the existence of the **project-conventions skill** at the agreed path (default: `.vibe/skills/<project>/SKILL.md` for Mistral Vibe; root-agnostic for other runtimes). If the path is explicitly named in the task instruction, that path takes precedence.

**Action**:
- If the skill exists, load it and proceed to **human review**.
- If the skill does not exist, delegate to **ansible-scout** for discovery.

Sources: [workflows/discovery-gate.md](workflows/discovery-gate.md#L13-L16), [agents/ansible-scout/agent.yaml](agents/ansible-scout/agent.yaml#L1-L32)

---

### Step 2: Scout's Discovery Process
If the project skill is missing or stale, **ansible-scout** is delegated to:
1. **Inventory the repository** in a strict order:
   - **Graph-assisted discovery**: Use `codebase-memory` tools (`list_projects`, `index_status`, `detect_changes`) to identify candidate paths. If the project is unindexed, the index is stale, or coverage is unknown, fall back to **source reads** for verification.
   - **Repository skeleton**: Identify roles (`roles/`), playbooks (`playbooks/`), entry playbooks, inventory layout (`inventory/`, `group_vars/`, `host_vars/`), and tracking documents (`goals/`, `docs/`, `AGENTS.md`, `README.md`).
   - **Variable scoping**: Record Tier 1 (group_vars/host_vars) and Tier 2 (`<role>_` prefix in defaults) conventions, registered-var prefixes, and distro-specific vars.
   - **Task conventions**: Document Task Dispatcher Pattern usage, tag conventions, `backup: true` discipline, feature-flag dialect, dead handlers, and `tasks/assert.yml` coverage. Include **modularity facts** (Sandi Metz budgets: largest `tasks/*.yml` line count and task count per role).
   - **Platforms and verification**: Identify supported distributions, package managers, init expectations, and the project's verification commands (lint, molecule, check-mode, pre-commit).
   - **Layer boundaries**: Clarify which paths Ansible owns vs. other layers and any `$HOME`-write rules.

2. **Author/refresh the project skill** at the agreed path with sections for:
   - Repository Layout
   - Variable Scoping
   - Conventions
   - Verification
   - Layer Boundaries

3. **Verify all material facts** against source where graph coverage is partial, stale, or unknown.

**Constraints**:
- **Read-only**: The Scout must not modify any file except the project skill.
- **No execution**: Prohibited from running `ansible-playbook` against real hosts or mutating ansible server tools.
- **No commits**: The Scout does not commit any changes.

Sources: [agents/ansible-scout/RULES.md](agents/ansible-scout/RULES.md#L1-L42), [agents/ansible-scout/DUTIES.md](agents/ansible-scout/DUTIES.md#L1-L25)

---
### Step 3: Scout's Report
After discovery, **ansible-scout** reports back to the orchestrator with:
1. **Skill path**: Location of the written/refreshed project skill.
2. **One-paragraph project summary**: Concise overview of the repository.
3. **Notable conventions**: Key findings on scoping, tags, assert discipline, etc.
4. **Gaps or inconsistencies**: Missing assert files, mixed dialects, or other issues.
5. **Phase recommendation**: Suggested entry phase for the pending work (e.g., Specifier, Implementer).
6. **Graph usage summary**: Project index status, coverage result, and areas where source verification was required.

Sources: [workflows/discovery-gate.md](workflows/discovery-gate.md#L19-L26), [agents/ansible-scout/RULES.md](agents/ansible-scout/RULES.md#L35-L42)

---
### Step 4: Human Review and Gate Decision
The orchestrator presents the Scout's report to the **human user** for review. The gate passes **only** when the following criteria are met:
- [ ] The project skill exists at the agreed path with **valid frontmatter**.
- [ ] The orchestrator has read the skill and **summarized the conventions** to the user.
- [ ] The user has **reviewed the inventory** and confirms it reflects the repository.

**Failure Conditions**:
The gate **fails or loops** if:
- The inventory contradicts the repository.
- Graph-derived facts were not source-verified where coverage was unknown.
- The user disagrees with a recorded convention.

**Resolution**:
In all failure cases, the orchestrator **re-delegates to ansible-scout** with **specific feedback** to address the discrepancies.

Sources: [workflows/discovery-gate.md](workflows/discovery-gate.md#L28-L37), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L14-L25)

---
## Pipeline Integration

### Role in the Pipeline
The Discovery Gate is the **first step** in the `ansible-manager-pipeline.yaml` and is defined as:
```yaml
- id: discovery_gate
  action: "Gate check — the project skill exists, is nonempty, reflects the repository, and the human has reviewed it (re-discovery via ansible-scout when conventions drift)"
  agent: ansible-manager
  depends_on: [discover]
  conditions:
    - ${{ steps.discover.outputs.project_skill != 'missing' }}
  outputs: [discovery_approved]
```
**Dependencies**:
- Requires the `discover` step (executed by **ansible-scout**) to complete successfully.
- The condition `${{ steps.discover.outputs.project_skill != 'missing' }}` must evaluate to `true`.

**Outputs**:
- `discovery_approved`: Boolean flag indicating gate passage.

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L14-L25)

---
### Cross-Cutting Concerns
1. **Re-discovery on Drift**:
   The Scout is **independently delegatable**. If any phase detects that the project skill no longer matches the repository (e.g., due to external changes), the workflow routes back to the `discover` step for a fresh inventory.

2. **Error Handling**:
   - **Gate failure**: The card is returned to the responsible phase (Scout) with specific feedback. The orchestrator re-delegates once with an **evidence-or-nothing brief**. A second failure or unreproducible claim **stops the route** and escalates to the user.
   - **Stale project facts**: Automatically routes back to the `discover` step.

3. **Segregation of Duties**:
   - **ansible-scout** is assigned the **checker** role, with permissions limited to `review`, `audit`, `execute`, and `report`.
   - The **orchestrator** (ansible-manager) holds the `review`, `approve`, and `submit` permissions but **never performs phase work**.
   - **Conflict enforcement**: Strict segregation ensures that the checker (Scout) cannot also act as a maker (e.g., Implementer).

Sources: [agent.yaml](agent.yaml#L100-L120), [agents/ansible-scout/agent.yaml](agents/ansible-scout/agent.yaml#L20-L32)

---
## Compliance and Governance

### Audit Trail
The Discovery Gate is a **critical control point** for compliance. The following are logged:
- **Project skill path and content**: Verified as the single source of truth for repository conventions.
- **Human review confirmation**: The user's explicit approval is recorded.
- **Re-delegation feedback**: Any loops back to the Scout include the specific discrepancies identified.

**Retention**:
- Audit logs are retained for **1 year** in structured JSON format, including:
  - Prompts and responses
  - Tool calls
  - Decision pathways
  - Timestamps

Sources: [agent.yaml](agent.yaml#L40-L60)

---
### Risk Mitigation
| Risk | Mitigation Strategy |
|------|---------------------|
| **Stale project facts** | Re-run Scout on drift; route back to `discover` step. |
| **Incorrect conventions** | Human review required; Scout verifies all facts against source. |
| **Graph coverage gaps** | Fall back to source verification for areas with partial/stale/unknown coverage. |
| **Unauthorized modifications** | Scout is restricted to read-only operations (except for the project skill). |
| **Propagation of errors** | Gate fails if inventory contradicts repository; no downstream work begins until approval. |

Sources: [workflows/discovery-gate.md](workflows/discovery-gate.md#L35-L37), [agents/ansible-scout/RULES.md](agents/ansible-scout/RULES.md#L20-L30)

---
## Practical Example

### Scenario: New Project Onboarding
1. **Trigger**: User requests work on a new Ansible repository.
2. **Action**: Orchestrator checks for `.vibe/skills/<project>/SKILL.md` → **not found**.
3. **Delegation**: Orchestrator delegates to **ansible-scout**.
4. **Scout Workflow**:
   - Uses `codebase-memory` to list projects → identifies the target repository.
   - Detects `index_status` is stale → falls back to source reads for `roles/`, `playbooks/`, and `inventory/`.
   - Discovers:
     - 5 roles with Tier 2 variable prefixes.
     - `group_vars/` with Tier 1 variables.
     - `tasks/assert.yml` missing in 2 roles.
     - Molecule and ansible-lint configured for verification.
   - Authors `SKILL.md` at `.vibe/skills/new-project/SKILL.md`.
5. **Report**:
   - Skill path: `.vibe/skills/new-project/SKILL.md`
   - Summary: "5-role Ansible project with Tier 1/2 scoping, missing assert files in roles A and B."
   - Conventions: Tier 2 prefixes, `backup: true` on all `template` tasks.
   - Gaps: Missing `tasks/assert.yml` in roles A and B.
   - Recommendation: Enter at **Specifier** phase to design assert files.
   - Graph: Index stale; source verification used for all facts.
6. **Human Review**:
   - Orchestrator presents the report to the user.
   - User reviews `SKILL.md` and confirms it matches the repository.
7. **Gate Passage**: Criteria met → proceed to **Specifier** phase.

Sources: [workflows/discovery-gate.md](workflows/discovery-gate.md#L13-L26), [agents/ansible-scout/RULES.md](agents/ansible-scout/RULES.md#L1-L42)

---
## Next Steps

To deepen your understanding of the pipeline's architecture and workflow:
- Explore the **6-phase pipeline** in detail: [The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect)
- Understand the **orchestrator's role** in managing gates and evidence: [Role of the Orchestrator: Delegation, Evidence Verification, and Reconciliation](7-role-of-the-orchestrator-delegation-evidence-verification-and-reconciliation)
- Review **error handling** mechanisms for gate failures: [Error Handling: Gate Failures, Blockers, and Stale Project Facts](14-error-handling-gate-failures-blockers-and-stale-project-facts)

For hands-on implementation:
- Learn how to **configure the pipeline**: [Structured Workflow: Steps, Gates, and Conditions in `ansible-manager-pipeline.yaml`](12-structured-workflow-steps-gates-and-conditions-in-ansible-manager-pipeline-yaml)
- Study **sub-agent responsibilities**: [Sub-Agent Responsibilities: Scout, Specifier, Implementer, Cleaner, Hardener, QA, Architect, and Builder](8-sub-agent-responsibilities-scout-specifier-implementer-cleaner-hardener-qa-architect-and-builder)