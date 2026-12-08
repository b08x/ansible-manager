This page documents the five **MCP-compatible tools** integrated into the `ansible-manager` ecosystem, their architectural roles, and how they enable the **discovery-gated 6-phase pipeline**. These tools provide the foundational capabilities for **read-only discovery**, **documentation lookup**, **graph-based code analysis**, **repository wiki access**, and **kanban workflow management** across all pipeline phases.

---

## Architectural Overview

The MCP tools in `ansible-manager` are **stateless**, **role-aligned**, and **phase-specific**. They expose capabilities via **stdio-based MCP servers** and are invoked through a **unified input schema** (tool + parameters). Below is a high-level architecture diagram:

```mermaid
graph TD
    %% MCP Tools Layer
    subgraph MCP_Tools["MCP-Compatible Tools"]
        A[ansible\n(ansible-dev-tools)] -->|Best Practices & Lint| B[ansible-scout]
        A -->|Environment Info| B
        A -->|Lint & Navigator| C[ansible-implementer]
        A -->|Lint --fix| D[ansible-cleaner]

        E[codebase-memory\n(Graph Tools)] -->|Discovery & Analysis| B
        E -->|Architecture Queries| F[ansible-architect]
        E -->|Trace Paths| G[ansible-specifier]

        H[context7\n(Library Docs)] -->|Pattern Baselines| F
        H -->|Upstream Guidelines| B
        H -->|EE Documentation| I[ansible-builder]

        J[deepwiki\n(Repo Wiki)] -->|Secondary Research| B
        J -->|Repository Context| F

        K[trackboi\n(Kanban Board)] -->|Task Delegation| L[ansible-manager]
        K -->|Card Reads| B
        K -->|Card Reads| C
        K -->|Card Reads| D
        K -->|Card Reads| M[ansible-hardener]
        K -->|Card Reads| N[ansible-qa]
        K -->|Card Reads| F
    end

    %% Pipeline Phases
    subgraph Pipeline["6-Phase Pipeline"]
        B -->|Project Skill| P1[Discovery Gate]
        P1 --> G
        G -->|Design Doc| P2[Design Gate]
        P2 --> C
        C --> D
        D --> M
        M --> N
        N -->|QA Verdict| F
        F -->|Audit Report| P3[Reconcile]
    end

    L -->|Orchestrates| Pipeline
    L -->|Kanban Sync| K
```

**Key Insight**: The tools are **not phase-exclusive** but are **role-aligned** — `codebase-memory` and `context7` are primarily used by **checkers** (scout, QA, architect), while `trackboi` is the **orchestrator's domain** (ansible-manager). The `ansible` tool bridges **maker** and **checker** roles via lint/navigator capabilities.

Sources: [agent.yaml](agent.yaml#L1-L142), [tools/ansible.yaml](tools/ansible.yaml#L1-L45), [tools/codebase-memory.yaml](tools/codebase-memory.yaml#L1-L54), [tools/context7.yaml](tools/context7.yaml#L1-L38), [tools/deepwiki.yaml](tools/deepwiki.yaml#L1-L34), [tools/trackboi.yaml](tools/trackboi.yaml#L1-L46)

---

## Tool Capabilities and Role Alignment

### 1. **ansible** (ansible-dev-tools MCP Server)
**Purpose**: Provides **Ansible-specific tooling** for best practices, environment introspection, linting, and check-mode navigation.
**Role Alignment**: **Maker (Implementer, Cleaner) + Checker (Scout, QA)**

| Capability | Tool Name | Primary Users | Read/Write | Cost | Confirmation Required |
|------------|-----------|---------------|------------|------|------------------------|
| Best Practices | `ansible_content_best_practices` | Scout, Specifier, Architect | Read-only | Medium | Yes |
| Environment Info | `ansible_ade_environment_info` | Scout, Manager | Read-only | Medium | Yes |
| Tool Inventory | `ansible_list_available_tools` | Scout | Read-only | Medium | Yes |
| Linting | `ansible_ansible_lint` | Implementer, Cleaner, QA | Read-only (fix via Cleaner) | Medium | Yes |
| Check-Mode Navigator | `ansible_ansible_navigator` | Implementer, QA | Read-only (check-mode only) | Medium | Yes |

**Key Constraints**:
- **`check_mode: true`** is **mandatory** for all `ansible_ansible_navigator` invocations by agent sessions.
- **`write_mode: false`** by default; **lint `--fix`** is **exclusively** permitted in the **ansible-cleaner** phase.
- **Never** used for **real mutation runs** (prohibited across all agents).

**Integration Pattern**:
```yaml
# Example: ansible-implementer invoking lint
tool: ansible_ansible_lint
file_path: roles/my_role/tasks/main.yml
check_mode: true
write_mode: false
```

Sources: [tools/ansible.yaml](tools/ansible.yaml#L1-L45), [agents/ansible-implementer/DUTIES.md](agents/ansible-implementer/DUTIES.md#L1-L38), [agents/ansible-cleaner/DUTIES.md](agents/ansible-cleaner/DUTIES.md#L1-L34)

---

### 2. **codebase-memory** (Graph-Based Discovery)
**Purpose**: Enables **graph-verified discovery** of the codebase via a **knowledge graph** (nodes = symbols, edges = relationships).
**Role Alignment**: **Checker (Scout, QA, Architect) + Maker (Specifier)**

| Capability | Tool Name | Primary Users | Read/Write | Cost | Confirmation Required |
|------------|-----------|---------------|------------|------|------------------------|
| Project Listing | `list_projects` | Scout | Read-only | Low | No |
| Index Status | `index_status` | Scout | Read-only | Low | No |
| Change Detection | `detect_changes` | Scout | Read-only | Low | No |
| Coverage Check | `check_index_coverage` | Scout, QA | Read-only | Low | No |
| Architecture Query | `get_architecture` | Architect, Specifier | Read-only | Low | No |
| Graph Search | `search_graph` | Scout, Architect | Read-only | Low | No |
| Code Search | `search_code` | Scout, Specifier | Read-only | Low | No |
| Path Tracing | `trace_path` | Specifier, Architect | Read-only | Low | No |
| Snippet Retrieval | `get_code_snippet` | All | Read-only | Low | No |
| Custom Query | `query_graph` | Architect | Read-only | Low | No |
| Schema Query | `get_graph_schema` | Scout | Read-only | Low | No |

**Key Constraints**:
- **Shallow traces only**: `depth: 1` for **scout discipline** (avoid deep recursion).
- **Project-scoped**: All queries require a `project` parameter (repo path or name).
- **Coverage gaps**: Returns **missed ranges** for evidence verification.

**Integration Pattern**:
```yaml
# Example: ansible-scout tracing a function
tool: trace_path
project: /home/b08x/WorkspaceV3/Syncopated/opengap-agents/ansible-manager
function_name: "my_role::main"
direction: outbound
depth: 1
```

Sources: [tools/codebase-memory.yaml](tools/codebase-memory.yaml#L1-L54), [agents/ansible-scout/DUTIES.md](agents/ansible-scout/DUTIES.md#L1-L25), [agents/ansible-architect/DUTIES.md](agents/ansible-architect/DUTIES.md#L1-L34)

---

### 3. **context7** (Library Documentation Lookup)
**Purpose**: Retrieves **up-to-date documentation and code examples** for **Ansible and related libraries** (e.g., `ansible-builder`).
**Role Alignment**: **Checker (Scout, Architect) + Maker (Specifier, Builder)**

| Capability | Tool Name | Primary Users | Read/Write | Cost | Confirmation Required |
|------------|-----------|---------------|------------|------|------------------------|
| Library ID Resolution | `resolve-library-id` | Scout, Architect, Builder | Read-only | Low | No |
| Documentation Query | `query-docs` | All | Read-only | Low | No |

**Key Constraints**:
- **Scoped queries**: Each `query-docs` call must specify a **single scoped concept** (e.g., "execution environment definitions").
- **Language ranking**: Supports `language` parameter to prioritize examples (e.g., `yaml` for Ansible).

**Integration Pattern**:
```yaml
# Example: ansible-builder querying EE docs
tool: query-docs
library_id: "/ansible/ansible-builder"
query: "execution-environment.yml syntax"
language: yaml
```

Sources: [tools/context7.yaml](tools/context7.yaml#L1-L38), [agents/ansible-builder/DUTIES.md](agents/ansible-builder/DUTIES.md#L1-L36)

---
---
### 4. **deepwiki** (Repository Documentation)
**Purpose**: Provides **secondary research** via **repository wiki access** (e.g., GitHub wikis).
**Role Alignment**: **Checker (Scout, Architect)**

| Capability | Tool Name | Primary Users | Read/Write | Cost | Confirmation Required |
|------------|-----------|---------------|------------|------|------------------------|
| Wiki Structure | `read_wiki_structure` | Scout, Architect | Read-only | Low | No |
| Wiki Contents | `read_wiki_contents` | Scout, Architect | Read-only | Low | No |
| Wiki Q&A | `ask_wiki_question` | Scout, Architect | Read-only | Low | No |

**Key Constraints**:
- **Repository-scoped**: Requires `repo_name` in `owner/repo` format (e.g., `mistralai/mistral-vibe`).
- **Secondary source**: Used **alongside** `context7` for **supplemental context**.

**Integration Pattern**:
```yaml
# Example: ansible-scout querying a repo wiki
tool: ask_wiki_question
repo_name: "ansible/ansible"
question: "What are the recommended patterns for role defaults?"
```

Sources: [tools/deepwiki.yaml](tools/deepwiki.yaml#L1-L34)

---
---
### 5. **trackboi** (Kanban Workflow Management)
**Purpose**: Manages the **orchestrator's kanban board** for **task delegation, tracking, and reconciliation**.
**Role Alignment**: **Orchestrator (ansible-manager) + Read-Only for All Sub-Agents**

| Capability | Tool Name | Primary Users | Read/Write | Cost | Confirmation Required |
|------------|-----------|---------------|------------|------|------------------------|
| Agent Orientation | `orient_agent` | All | Read-only | Low | No |
| Board Creation | `create_board` | Manager | Write | Low | No |
| Column Creation | `create_column` | Manager | Write | Low | No |
| Card Creation | `create_card` | Manager | Write | Low | No |
| Card Movement | `move_card` | Manager | Write | Low | No |
| Card Comment | `add_card_comment` | Manager | Write | Low | No |
| Card Retrieval | `get_card` | All | Read-only | Low | No |
| Card Listing | `list_cards` | All | Read-only | Low | No |

**Key Constraints**:
- **Board naming**: Boards are named after the **work request** (e.g., `ansible-role-nginx`).
- **Pipeline-mirroring columns**: Columns **must** align with pipeline phases:
  `Backlog` → `Specified` → `Implementing` → `Cleaning` → `Hardening` → `QA` → `Architect-Review` → `Done`.
- **Sub-agent restrictions**:
  - **Read-only**: Sub-agents (Scout, Specifier, etc.) **cannot** create, move, or comment on cards.
  - **Embedded card body**: The **spawn message** includes the **authoritative card body** (Markdown with scope, files, acceptance criteria).
  - **Evidence reporting**: Sub-agents **report in their reply**, not on the board. The **Lead (ansible-manager)** transcribes verified evidence.

**Integration Pattern**:
```yaml
# Example: ansible-manager creating a task card
tool: create_card
board_name: "ansible-role-nginx"
column: "Implementing"
title: "Implement nginx role tasks per design spec"
body: |
  ## Scope
  - File: `roles/nginx/tasks/main.yml`
  - Tags: `nginx`, `web`
  ## Acceptance Criteria
  - [ ] Syntax-check passes
  - [ ] `ansible-lint` passes
  - [ ] `--check` mode succeeds
parent_id: "work-request-123"
```

Sources: [tools/trackboi.yaml](tools/trackboi.yaml#L1-L46), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L1-L85), [agents/ansible-implementer/DUTIES.md](agents/ansible-implementer/DUTIES.md#L20-L25)

---
---
## Tool Comparison Matrix

| Tool | Primary Role | Read/Write | Cost | Confirmation | Key Use Cases | Phase Alignment |
|------|--------------|------------|------|--------------|---------------|-----------------|
| **ansible** | Maker + Checker | Read-only (except Cleaner `--fix`) | Medium | Yes | Best practices, linting, check-mode navigation | 0 (Scout), 2 (Implementer), 3 (Cleaner), 5 (QA) |
| **codebase-memory** | Checker + Maker | Read-only | Low | No | Discovery, architecture queries, path tracing | 0 (Scout), 1 (Specifier), 6 (Architect) |
| **context7** | Checker + Maker | Read-only | Low | No | Library docs, upstream guidelines | 0 (Scout), 1 (Specifier), 6 (Architect), Builder |
| **deepwiki** | Checker | Read-only | Low | No | Repository wiki, supplemental research | 0 (Scout), 6 (Architect) |
| **trackboi** | Orchestrator | Read/Write (Manager only) | Low | No | Kanban management, task delegation | All (Manager) + Read-only for all |

Sources: [tools/ansible.yaml](tools/ansible.yaml#L1-L45), [tools/codebase-memory.yaml](tools/codebase-memory.yaml#L1-L54), [tools/context7.yaml](tools/context7.yaml#L1-L38), [tools/deepwiki.yaml](tools/deepwiki.yaml#L1-L34), [tools/trackboi.yaml](tools/trackboi.yaml#L1-L46)

---
---
## Integration with the Pipeline

### **Phase 0: Discovery (ansible-scout)**
- **Tools Used**: `codebase-memory`, `ansible` (read-only), `context7`, `deepwiki`, `trackboi` (read-only).
- **Workflow**:
  1. **Inventory**: Uses `codebase-memory` (`list_projects`, `get_architecture`, `search_graph`) to map the codebase.
  2. **Conventions**: Queries `ansible_content_best_practices` for upstream guidelines.
  3. **Environment**: Uses `ansible_ade_environment_info` to capture Ansible version, collections, and tool status.
  4. **Research**: Uses `context7` and `deepwiki` for supplemental documentation.
  5. **Handoff**: Reports findings to `ansible-manager` via `trackboi` (read-only card context).

Sources: [agents/ansible-scout/DUTIES.md](agents/ansible-scout/DUTIES.md#L1-L25), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L10-L15)

---
### **Phase 1: Design (ansible-specifier)**
- **Tools Used**: `codebase-memory` (trace_path, search_graph), `context7`, `ansible_content_best_practices`.
- **Workflow**:
  1. **Trace Dependencies**: Uses `trace_path` to validate design assumptions.
  2. **Pattern Baselines**: Queries `context7` for upstream Ansible patterns.
  3. **Guidelines**: Consults `ansible_content_best_practices` for variable scoping and naming.

Sources: [agents/ansible-specifier/DUTIES.md](agents/ansible-specifier/DUTIES.md#L1-L25)

---
### **Phases 2-3: Implementation & Refactoring (ansible-implementer, ansible-cleaner)**
- **Tools Used**: `ansible` (lint, navigator), `codebase-memory` (read-only), `trackboi` (read-only).
- **Workflow**:
  1. **Write Code**: Implementer writes Ansible files per design.
  2. **Lint**: Uses `ansible_ansible_lint` (check-mode only).
  3. **Navigate**: Uses `ansible_ansible_navigator` (check-mode only).
  4. **Refactor**: Cleaner uses `ansible_ansible_lint --fix` (only phase permitted to write via lint).

Sources: [agents/ansible-implementer/DUTIES.md](agents/ansible-implementer/DUTIES.md#L1-L38), [agents/ansible-cleaner/DUTIES.md](agents/ansible-cleaner/DUTIES.md#L1-L34)

---
### **Phase 4: Hardening (ansible-hardener)**
- **Tools Used**: `ansible` (lint, navigator), `codebase-memory` (read-only), `trackboi` (read-only).
- **Workflow**:
  1. **Assertions**: Adds pre-flight assertions and idempotency checks.
  2. **Security Lint**: Runs `ansible-lint` with security rules.
  3. **Verification**: Uses `ansible_ansible_navigator` in check-mode.

Sources: [agents/ansible-hardener/DUTIES.md](agents/ansible-hardener/DUTIES.md#L1-L34)

---
### **Phase 5: Verification (ansible-qa)**
- **Tools Used**: `ansible` (lint, navigator), `codebase-memory` (read-only), `trackboi` (read-only).
- **Workflow**:
  1. **Full Suite**: Runs `ansible-lint`, `--check --diff`, `molecule`, `pre-commit`.
  2. **Coverage**: Uses `codebase-memory` to verify test coverage.

Sources: [agents/ansible-qa/DUTIES.md](agents/ansible-qa/DUTIES.md#L1-L34)

---
### **Phase 6: Audit (ansible-architect)**
- **Tools Used**: `codebase-memory`, `context7`, `deepwiki`, `trackboi` (read-only).
- **Workflow**:
  1. **Pattern Compliance**: Uses `codebase-memory` to audit against the **15 Ansible patterns**.
  2. **Documentation**: Queries `context7` for upstream baselines.
  3. **Wiki Research**: Uses `deepwiki` for repository-specific context.

Sources: [agents/ansible-architect/DUTIES.md](agents/ansible-architect/DUTIES.md#L1-L34)

---
### **Cross-Cutting: Execution Environments (ansible-builder)**
- **Tools Used**: `context7` (ansible-builder docs), `ansible` (environment info), `trackboi` (read-only).
- **Workflow**:
  1. **EE Definitions**: Writes `execution-environment.yml` and dependency files.
  2. **Build**: Runs `ansible-builder create/build`.
  3. **Verification**: Uses `ansible_ansible_navigator` with `--ee true`.

Sources: [agents/ansible-builder/DUTIES.md](agents/ansible-builder/DUTIES.md#L1-L36)

---
---
## Compliance and Governance

| Tool | Segregation of Duties | Risk Tier | Audit Logging | Human-in-the-Loop |
|------|-----------------------|-----------|---------------|-------------------|
| **ansible** | Maker/Checker conflict avoided via phase isolation | Standard | Yes (tool calls, outputs) | Conditional (gate failures) |
| **codebase-memory** | Read-only; no conflict | Low | Yes | No |
| **context7** | Read-only; no conflict | Low | Yes | No |
| **deepwiki** | Read-only; no conflict | Low | Yes | No |
| **trackboi** | Orchestrator-only writes; sub-agents read-only | Standard | Yes (board state changes) | Yes (card delegation) |

**Key Policies**:
- **No autonomous writes**: Only `ansible-manager` can write to `trackboi`; sub-agents are **read-only**.
- **Evidence standard**: All tool outputs must be **verifiable** and **reproducible** (e.g., lint results, trace paths).
- **Cost control**: High-cost tools (`ansible`) require **explicit confirmation**; low-cost tools (`codebase-memory`, `context7`) do not.

Sources: [agent.yaml](agent.yaml#L40-L142)

---
---
## Next Steps

To deepen your understanding of how these tools integrate with the pipeline:
1. **Pipeline Structure**: Explore the [The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect) page for a detailed breakdown of phase interactions.
2. **Agent Roles**: Review [Sub-Agent Responsibilities: Scout, Specifier, Implementer, Cleaner, Hardener, QA, Architect, and Builder](8-sub-agent-responsibilities-scout-specifier-implementer-cleaner-hardener-qa-architect-and-builder) to understand how tools map to agent duties.
3. **Runtime Configuration**: See [Mapping Abstract Capabilities to Runtime Tools](4-mapping-abstract-capabilities-to-runtime-tools) for how these MCP tools are exposed in different runtime environments (Mistral Vibe, Antigravity CLI).
4. **Compliance**: Refer to [Compliance Framework: Risk Tier, Supervision, and Segregation of Duties](18-compliance-framework-risk-tier-supervision-and-segregation-of-duties) for governance policies.

For hands-on usage:
- **Scout Phase**: Start with [Quick Start: Setting Up and Running the Pipeline](2-quick-start-setting-up-and-running-the-pipeline) to see `codebase-memory` and `ansible` in action.
- **Builder Phase**: Check [Runtime-Neutral Skills: git-commit, sift-graph, ansible-patterns-anti-patterns, ist-gray-iac-ansible, and ansible-builder](16-runtime-neutral-skills-git-commit-sift-graph-ansible-patterns-anti-patterns-ist-gray-iac-ansible-and-ansible-builder) for `ansible-builder` integration details.