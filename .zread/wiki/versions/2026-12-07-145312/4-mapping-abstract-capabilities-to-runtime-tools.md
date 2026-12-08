This page details how **ansible-manager** translates **runtime-neutral abstract capabilities** into **concrete tool invocations** across supported execution environments (Mistral Vibe, Antigravity CLI). It serves as the authoritative reference for understanding how high-level operations (read, write, search, etc.) are implemented in each runtime, ensuring deterministic behavior regardless of the host environment.

---

## Abstract Capability Vocabulary
The core of **ansible-manager** is designed around a **closed set of 8 abstract capabilities**, defined in [`config/default.yaml`](config/default.yaml#L1-L27). These capabilities represent the fundamental operations required by the orchestrator and its sub-agents to execute the 6-phase pipeline.

| **Capability**       | **Purpose**                                                                                     | **Default Permission** |
|-----------------------|-------------------------------------------------------------------------------------------------|------------------------|
| `read`               | Read-only file access within the target project.                                               | `allow`                |
| `write`              | Create new files within the target project.                                                    | `ask`                  |
| `edit`               | Modify existing files within the target project.                                               | `ask`                  |
| `search`             | Code search (graph tools preferred; grep/ripgrep fallback).                                    | `allow`                |
| `shell`              | Execute allowlisted shell commands (check-mode and read-only discovery only).                 | `ask`                  |
| `delegate`           | Spawn a phase sub-agent with a full-context task message and await its reply.                  | `allow`                |
| `ask-user`           | Present a question or approval gate to the user.                                               | `allow`                |
| `todo`               | Maintain the orchestrator's task list for the current request.                                 | `allow`                |

**Key Insight**: The orchestrator **never performs phase work itself**—it relies on these capabilities to delegate tasks to sub-agents (e.g., `ansible-scout`, `ansible-implementer`) while enforcing **Segregation of Duties (SoD)**. The abstract design ensures that the pipeline remains **runtime-neutral**, with environment-specific mappings handled in variant configurations.

Sources: [config/default.yaml](config/default.yaml#L1-L27)

---

## Runtime-Specific Mappings
The abstract capabilities are **mapped to runtime-specific tools** in two variant configurations:
1. **Mistral Vibe** (`config/mistral-vibe.yaml`)
2. **Antigravity CLI** (`config/antigravity-cli.yaml`)

Each variant defines:
- The **tool name** for each capability.
- **Permission rules** (e.g., `always`, `ask`).
- **Allowlists/denylists** for shell commands.
- **Sub-agent spawn protocols**.

---

### Mistral Vibe Mapping
Mistral Vibe provides a rich set of built-in tools, but lacks dedicated search and task management capabilities. These gaps are addressed by mapping `search` to `bash` (using `rg`/`grep`) and `todo` to the built-in `todo` tool.

| **Abstract Capability** | **Mistral Vibe Tool** | **Permission** | **Notes**                                                                                     |
|-------------------------|------------------------|----------------|-----------------------------------------------------------------------------------------------|
| `read`                  | `read_file`            | `always`       | Read-only file access.                                                                        |
| `write`                 | `write_file`           | `ask`          | File creation requires user approval.                                                         |
| `edit`                  | `edit`                 | `ask`          | File modification requires user approval.                                                     |
| `search`                | `bash`                 | `ask`          | No dedicated search tool; uses `rg`/`grep` via shell.                                         |
| `shell`                 | `bash`                 | `ask`          | Allowlisted commands include `ansible-playbook --check`, `git`, and read-only utilities.      |
| `delegate`              | `agents.spawn`         | `always`       | Spawns sub-agents with full-context task messages.                                            |
| `ask-user`              | `ask_user_question`    | `always`       | Presents approval gates or questions to the user.                                             |
| `todo`                  | `todo`                 | `always`       | Maintains the orchestrator's task list.                                                       |

**Shell Command Allowlist**:
Mistral Vibe enforces a **strict allowlist** for shell commands, ensuring only **check-mode** and **read-only** operations are permitted. Examples include:
- `ansible-playbook --syntax-check`
- `ansible-lint`
- `git status`, `git diff`, `git log`
- `rg`, `grep`, `fd`, `tree`, `cat`, `ls`
- `podman`, `docker` (for containerized builds)
- `python3`, `pytest`, `pre-commit`, `yamllint`

**Sub-Agent Spawn Protocol**:
- **Tool**: `agents.spawn`
- **Message Format**: `Task card: <card-id>. <Distilled task body.>`
- **Behavior**: Waits for child completion (`wait_for: child_completion`) and reviews output against phase gates before proceeding.

**Enabled MCP Tools**:
Mistral Vibe enables the following MCP-compatible tools (prefixed with `connector_`, `codebase_memory_mcp_`, etc.):
- `codebase-memory_mcp_*` (graph-verified discovery)
- `context7_*` (library documentation lookups)
- `connector_deepwiki_*` (repository documentation)
- `ansible_*` (Ansible dev tools)
- `trackboi_*` (kanban board management)

Sources: [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L1-L110)

---

### Antigravity CLI Mapping
Antigravity CLI uses a distinct tooling ecosystem, with **permission rules** defined using the `action(target)` syntax. Unlike Mistral Vibe, it provides dedicated tools for search (`grep_search`) and file editing (`replace_file_content`).

| **Abstract Capability** | **Antigravity CLI Tool** | **Permission**               | **Notes**                                                                                     |
|-------------------------|---------------------------|------------------------------|-----------------------------------------------------------------------------------------------|
| `read`                  | `view_file`               | `allow` (via `read_file(/)`) | Recursive read access in the workspace root.                                                  |
| `write`                 | `write_to_file`           | `ask` (via `write_file(*)`)  | File creation requires user approval.                                                         |
| `edit`                  | `replace_file_content`    | `ask` (via `write_file(*)`)  | File modification requires user approval.                                                     |
| `search`                | `grep_search`             | `allow`                      | Dedicated search tool.                                                                        |
| `shell`                 | `run_command`             | `ask` (default)              | Commands not in the allowlist require approval.                                               |
| `delegate`              | `invoke_subagent`         | `allow`                      | Spawns sub-agents with full-context task messages.                                            |
| `ask-user`              | `ask_permission`          | `allow`                      | Presents approval gates or questions to the user.                                             |
| `todo`                  | `run_command`             | `ask`                        | No dedicated todo tool; uses command-line git memos as a fallback.                            |

**Permission Rules**:
Antigravity CLI uses a **three-tier permission system**:
1. **`allow`**: Explicitly permitted actions (e.g., `read_file(/)`, `command(git status)`).
2. **`ask`**: Actions that pause for user approval (e.g., `write_file(*)`, `command(*)`).
3. **`deny`**: Explicitly blocked actions (e.g., `command(rm -rf)`, `command(sudo)`).

**Key Allowlisted Commands**:
- `git status`, `git diff`, `git log`
- `ansible-lint`
- `ansible-playbook --syntax-check`
- `ansible-playbook --check`
- `ansible-playbook --tags assert --check`
- `wc`, `grep`, `ls`, `cat`, `head`, `tail`, `which`, `yamllint`

**Denied Commands**:
- `rm -rf`
- `sudo`
- Any `ansible-playbook` command **without `--check`** (to prevent host mutation).
- Writes to `.git/`, `~/.ssh`, or user home directories.

**Sub-Agent Spawn Protocol**:
- **Tool**: `invoke_subagent`
- **Message Format**: `Task card: <card-id>. <Distilled task body.>`
- **Behavior**: Uses a **sandboxed command execution policy** for sub-agents.

**Enabled MCP Tools**:
- `mcp(codebase-memory/*)`
- `mcp(context7/*)`
- `mcp(deepwiki/*)`
- `mcp(trackboi/*)` (board writes require approval)
- `mcp(ansible/*)` (all tools at `ask` permission)

Sources: [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L1-L75)

---
---
## MCP-Compatible Tools Overview
**ansible-manager** integrates **5 MCP-compatible tools**, each serving a distinct purpose in the pipeline. These tools are **runtime-neutral** and are exposed to both Mistral Vibe and Antigravity CLI via their respective configurations.

| **Tool**            | **Purpose**                                                                                     | **Key Capabilities**                                                                                     | **Read-Only** | **Requires Confirmation** | **Cost** |
|---------------------|-------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------|---------------|---------------------------|----------|
| **codebase-memory** | Graph-verified discovery of the target project.                                                | `list_projects`, `search_graph`, `search_code`, `trace_path`, `query_graph`, `get_architecture`       | Yes           | No                        | Low      |
| **context7**        | Library documentation lookups (e.g., Ansible best practices, tooling docs).                     | `resolve-library-id`, `query-docs`                                                                     | Yes           | No                        | Low      |
| **deepwiki**        | Repository documentation (e.g., wiki structure, Q&A).                                          | `read_wiki_structure`, `read_wiki_contents`, `ask_wiki_question`                                         | Yes           | No                        | Low      |
| **ansible**         | Ansible development and linting.                                                               | `ansible_content_best_practices`, `ansible_lint`, `ansible_navigator` (check-mode only)                | No            | Yes                       | Medium   |
| **trackboi**        | Kanban board management for tracking pipeline progress.                                        | `orient_agent`, `create_board`, `create_card`, `move_card`, `add_card_comment`                        | No            | No                        | Low      |

**Usage Context**:
- **Scout Phase**: Uses `codebase-memory` for graph-verified discovery and `context7`/`deepwiki` for documentation lookups.
- **Implementer/Hardener/QA Phases**: Uses `ansible` for linting, syntax checks, and `ansible-navigator` dry runs.
- **Orchestrator**: Uses `trackboi` to manage the kanban board (sole writer).

Sources:
- [tools/codebase-memory.yaml](tools/codebase-memory.yaml#L1-L54)
- [tools/context7.yaml](tools/context7.yaml#L1-L38)
- [tools/deepwiki.yaml](tools/deepwiki.yaml#L1-L34)
- [tools/ansible.yaml](tools/ansible.yaml#L1-L45)
- [tools/trackboi.yaml](tools/trackboi.yaml#L1-L46)

---
---
## Capability-to-Tool Relationship Diagram
The following **Mermaid diagram** illustrates how abstract capabilities map to runtime tools and MCP servers in both Mistral Vibe and Antigravity CLI.

```mermaid
%% Abstract Capabilities to Runtime Tools Mapping
flowchart TD
    %% Abstract Capabilities
    subgraph AbstractCapabilities["Abstract Capabilities (config/default.yaml)"]
        A1[read]
        A2[write]
        A3[edit]
        A4[search]
        A5[shell]
        A6[delegate]
        A7[ask-user]
        A8[todo]
    end

    %% Mistral Vibe Tools
    subgraph MistralVibe["Mistral Vibe (config/mistral-vibe.yaml)"]
        MV1[read_file]
        MV2[write_file]
        MV3[edit]
        MV4[bash]
        MV5[agents.spawn]
        MV6[ask_user_question]
        MV7[todo]
    end

    %% Antigravity CLI Tools
    subgraph AntigravityCLI["Antigravity CLI (config/antigravity-cli.yaml)"]
        AC1[view_file]
        AC2[write_to_file]
        AC3[replace_file_content]
        AC4[grep_search]
        AC5[run_command]
        AC6[invoke_subagent]
        AC7[ask_permission]
    end

    %% MCP Tools
    subgraph MCPTools["MCP-Compatible Tools (tools/*.yaml)"]
        MCP1[codebase-memory]
        MCP2[context7]
        MCP3[deepwiki]
        MCP4[ansible]
        MCP5[trackboi]
    end

    %% Mappings
    A1 -->|Mistral Vibe| MV1
    A2 -->|Mistral Vibe| MV2
    A3 -->|Mistral Vibe| MV3
    A4 -->|Mistral Vibe| MV4
    A5 -->|Mistral Vibe| MV4
    A6 -->|Mistral Vibe| MV5
    A7 -->|Mistral Vibe| MV6
    A8 -->|Mistral Vibe| MV7

    A1 -->|Antigravity CLI| AC1
    A2 -->|Antigravity CLI| AC2
    A3 -->|Antigravity CLI| AC3
    A4 -->|Antigravity CLI| AC4
    A5 -->|Antigravity CLI| AC5
    A6 -->|Antigravity CLI| AC6
    A7 -->|Antigravity CLI| AC7
    A8 -->|Antigravity CLI| AC5

    %% MCP Tools Usage
    MV4 -->|Uses| MCP1
    MV4 -->|Uses| MCP2
    MV4 -->|Uses| MCP3
    MV5 -->|Uses| MCP5
    AC5 -->|Uses| MCP1
    AC5 -->|Uses| MCP2
    AC5 -->|Uses| MCP3
    AC6 -->|Uses| MCP5
```

**Key Observations**:
1. **`search` and `shell`** in Mistral Vibe both map to `bash`, as there is no dedicated search tool.
2. **`todo`** in Antigravity CLI maps to `run_command` (no dedicated todo tool exists).
3. **MCP tools** are used by both runtimes but are invoked differently (e.g., `codebase_memory_mcp_*` in Mistral Vibe vs. `mcp(codebase-memory/*)` in Antigravity CLI).

---
---
## Permission Matrix
The following table compares **permission defaults** for each capability across the two runtimes. This ensures consistency in **user interaction patterns** (e.g., when approvals are required).

| **Capability** | **Default (config/default.yaml)** | **Mistral Vibe**               | **Antigravity CLI**            | **Notes**                                                                                     |
|----------------|------------------------------------|--------------------------------|--------------------------------|-----------------------------------------------------------------------------------------------|
| `read`         | `allow`                            | `always`                       | `allow` (via `read_file(/)`)   | Both runtimes allow read operations without user approval.                                    |
| `write`        | `ask`                              | `ask`                          | `ask` (via `write_file(*)`)    | File creation always requires user approval.                                                  |
| `edit`         | `ask`                              | `ask`                          | `ask` (via `write_file(*)`)    | File modification always requires user approval.                                              |
| `search`       | `allow`                            | `ask` (via `bash`)             | `allow` (via `grep_search`)    | Mistral Vibe requires approval for shell-based searches; Antigravity CLI allows it by default. |
| `shell`        | `ask`                              | `ask` (with allowlist)         | `ask` (with allowlist)         | Both runtimes require approval for shell commands, with strict allowlists.                   |
| `delegate`     | `allow`                            | `always`                       | `allow`                        | Sub-agent spawning is always allowed.                                                         |
| `ask-user`     | `allow`                            | `always`                       | `allow`                        | User prompts are always allowed.                                                              |
| `todo`         | `allow`                            | `always`                       | `ask` (via `run_command`)      | Mistral Vibe has a dedicated `todo` tool; Antigravity CLI uses `run_command`.                 |

**Critical Note**:
- **Shell commands** in both runtimes are **restricted to check-mode and read-only operations** (e.g., `--check`, `--syntax-check`). This enforces the **safety boundary** that prevents host mutation.
- **MCP tools** (e.g., `ansible_*`) may have **additional permission layers** (e.g., `requires_confirmation: true` in `tools/ansible.yaml`).

Sources:
- [config/default.yaml](config/default.yaml#L19-L27)
- [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L25-L110)
- [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L30-L75)

---
---
## Runtime Selection and Fallback Behavior
The orchestrator **dynamically selects the runtime configuration** based on the host environment. The following **decision flowchart** illustrates how the system determines which variant to use:

```mermaid
%% Runtime Selection Flowchart
flowchart TD
    A[Start: Host Environment Detected] --> B{Is Mistral Vibe?}
    B -->|Yes| C[Load config/mistral-vibe.yaml]
    B -->|No| D{Is Antigravity CLI?}
    D -->|Yes| E[Load config/antigravity-cli.yaml]
    D -->|No| F[Fallback: Use config/default.yaml + Warn User]
    C --> G[Map Capabilities to Mistral Vibe Tools]
    E --> H[Map Capabilities to Antigravity CLI Tools]
    G --> I[Execute Pipeline with Mistral Vibe Tools]
    H --> I
    F --> I
```

**Fallback Rules**:
1. If the host runtime is **neither Mistral Vibe nor Antigravity CLI**, the orchestrator falls back to `config/default.yaml` and issues a warning.
2. **Delegation is mandatory**: If the runtime lacks a delegation mechanism (e.g., no `agents.spawn` or `invoke_subagent`), the orchestrator **refuses to perform phase work** and instead states the required phase and checklist.
3. **Tool-name verification**: All tool names in variant configs are **pre-verified** against official documentation (see [MIGRATION.md](MIGRATION.md#L100-L120)).

Sources:
- [AGENTS.md](AGENTS.md#L40-L53)
- [MIGRATION.md](MIGRATION.md#L100-L120)

---
---
## Cross-Cutting Concerns
### Segregation of Duties (SoD)
The **abstract capabilities** are designed to align with the **SoD roles** defined in [`agent.yaml`](agent.yaml#L80-L142). For example:
- **`delegate`** is used by the **orchestrator** to spawn sub-agents (e.g., `ansible-implementer` as a **maker**).
- **`write`/`edit`** are restricted to **maker** and **executor** roles (e.g., `ansible-implementer`, `ansible-builder`).
- **`read`/`search`** are available to all roles but are **read-only** for **checker** and **auditor** roles.

**Conflict Example**:
- The **orchestrator** (role: `orchestrator`) **cannot** perform `write`/`edit` operations, as it conflicts with the **maker** role.
- The **ansible-qa** agent (role: `checker`) **cannot** modify implementation files but can run verification tools (e.g., `ansible-lint`).

Sources:
- [agent.yaml](agent.yaml#L80-L142)

---
### Safety Boundaries
Both runtimes enforce **safety boundaries** to prevent host mutation:
1. **Shell commands** are restricted to:
   - Check-mode operations (e.g., `--check`, `--syntax-check`).
   - Read-only utilities (e.g., `git status`, `ls`, `cat`).
   - Linting tools (e.g., `ansible-lint`, `yamllint`).
2. **File writes** are **always gated** (require user approval).
3. **MCP tools** like `ansible_*` are configured with `check_mode: true` by default (see [`tools/ansible.yaml`](tools/ansible.yaml#L20)).

**Example Denied Commands**:
- `ansible-playbook` **without `--check`** (blocked in both runtimes).
- `rm -rf`, `sudo` (explicitly denied in Antigravity CLI).
- Writes to `.git/` or `~/.ssh` (denied in Antigravity CLI).

Sources:
- [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L30-L60)
- [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L40-L70)
- [tools/ansible.yaml](tools/ansible.yaml#L20)

---
---
## Practical Examples
### Example 1: Scout Phase (Project Discovery)
**Objective**: Inventory the target project and author a project-conventions skill.

| **Step**               | **Abstract Capability** | **Mistral Vibe Tool**       | **Antigravity CLI Tool**   | **MCP Tools Used**               |
|------------------------|--------------------------|-----------------------------|-----------------------------|----------------------------------|
| Read project files     | `read`                   | `read_file`                 | `view_file`                 | `codebase-memory` (graph search) |
| Search for patterns    | `search`                 | `bash` (using `rg`)         | `grep_search`               | `codebase-memory` (trace_path)   |
| Query Ansible docs     | N/A                      | N/A                         | N/A                         | `context7` (query-docs)          |
| Create skill file      | `write`                  | `write_file` (ask)          | `write_to_file` (ask)       | N/A                              |
| Delegate to specifier  | `delegate`               | `agents.spawn`              | `invoke_subagent`           | `trackboi` (create_card)         |

**Permission Flow**:
1. `read_file`/`view_file` → **Allowed** (no approval).
2. `bash`/`grep_search` → **Allowed** (Mistral Vibe: `ask`; Antigravity CLI: `allow`).
3. `write_file`/`write_to_file` → **Ask** (user approval required).
4. `agents.spawn`/`invoke_subagent` → **Allowed** (no approval).

Sources:
- [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L10-L20)

---
### Example 2: Implementer Phase (Write Ansible Code)
**Objective**: Write production Ansible code per the approved design.

| **Step**               | **Abstract Capability** | **Mistral Vibe Tool**       | **Antigravity CLI Tool**   | **MCP Tools Used**               |
|------------------------|--------------------------|-----------------------------|-----------------------------|----------------------------------|
| Read design doc        | `read`                   | `read_file`                 | `view_file`                 | N/A                              |
| Edit role file         | `edit`                   | `edit` (ask)                | `replace_file_content` (ask)| N/A                              |
| Run syntax check       | `shell`                  | `bash` (ask)                | `run_command` (ask)         | `ansible` (ansible_lint)         |
| Verify with `--check`  | `shell`                  | `bash` (ask)                | `run_command` (ask)         | `ansible` (ansible_navigator)   |
| Update todo list       | `todo`                   | `todo`                      | `run_command` (ask)         | `trackboi` (move_card)           |

**Permission Flow**:
1. `read_file`/`view_file` → **Allowed**.
2. `edit`/`replace_file_content` → **Ask** (user approval required).
3. `bash`/`run_command` (for `ansible-playbook --check`) → **Ask** (but allowed due to allowlist).
4. `ansible_lint`/`ansible_navigator` → **Ask** (via MCP, `requires_confirmation: true`).

Sources:
- [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L30-L40)

---
---
## Validation and Testing
The **abstract capability mappings** are validated using:
1. **`opengap validate`**: Ensures all variant configs (`mistral-vibe.yaml`, `antigravity-cli.yaml`) define **all 8 capabilities**.
2. **Tool-name verification**: All tool names are cross-checked against official documentation (see [MIGRATION.md](MIGRATION.md#L100-L120)).
3. **Permission consistency**: The orchestrator verifies that permissions align with **SoD roles** (e.g., `write`/`edit` are `ask` for makers).

**Example Validation Command**:
```bash
opengap validate --config config/mistral-vibe.yaml --config config/antigravity-cli.yaml
```

Sources:
- [MIGRATION.md](MIGRATION.md#L100-L120)

---
---
## Next Steps
To deepen your understanding of how these mappings integrate with the broader system, explore:
1. **[The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect)** — Learn how capabilities are used in each phase.
2. **[Role of the Orchestrator: Delegation, Evidence Verification, and Reconciliation](7-role-of-the-orchestrator-delegation-evidence-verification-and-reconciliation)** — Understand how the orchestrator uses these tools to manage sub-agents.
3. **[MCP-Compatible Tools: ansible, codebase-memory, context7, deepwiki, and trackboi](15-mcp-compatible-tools-ansible-codebase-memory-context7-deepwiki-and-trackboi)** — Dive deeper into the MCP tools and their capabilities.
4. **[Runtime Configuration: Mistral Vibe, Antigravity CLI, and Defaults](3-configuring-runtimes-mistral-vibe-antigravity-cli-and-defaults)** — Explore the full runtime configurations.

---