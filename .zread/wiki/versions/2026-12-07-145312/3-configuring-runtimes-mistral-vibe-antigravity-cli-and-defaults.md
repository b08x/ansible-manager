This page details the **runtime-neutral capability abstraction** and its **concrete mappings** for Mistral Vibe and Antigravity CLI in the `ansible-manager` pipeline. It explains how abstract capabilities (e.g., `read`, `write`, `delegate`) are defined in `config/default.yaml` and mapped to runtime-specific tools in `config/mistral-vibe.yaml` and `config/antigravity-cli.yaml`. This design ensures **portability** across runtime environments while maintaining **consistent behavior** in the 6-phase pipeline.

---

## Architecture Overview
The runtime configuration follows a **three-layer abstraction**:
1. **Abstract Capabilities**: Defined in `config/default.yaml` as a runtime-neutral vocabulary.
2. **Runtime Mappings**: Concrete tool names and permissions for each runtime (Mistral Vibe, Antigravity CLI).
3. **Permission Policies**: Granular control over tool usage, aligned with compliance and segregation of duties.

```mermaid
graph TD
    A[Abstract Capabilities<br>(config/default.yaml)] --> B[Mistral Vibe Mapping<br>(config/mistral-vibe.yaml)]
    A --> C[Antigravity CLI Mapping<br>(config/antigravity-cli.yaml)]
    B --> D[Tool Permissions<br>(per_tool_permissions)]
    C --> E[Permission Rules<br>(allow/ask/deny)]
    D --> F[Runtime-Specific Behavior]
    E --> F
```

Sources: [config/default.yaml](config/default.yaml#L1-L27), [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L1-L110), [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L1-L75)

---

## Abstract Capabilities
The **runtime-neutral capabilities** are defined in `config/default.yaml` and serve as the **contract** for all agents, skills, and workflows. These capabilities are **closed-set** and cover all operations required by the pipeline.

| Capability      | Description                                                                                     | Default Permission |
|-----------------|-------------------------------------------------------------------------------------------------|--------------------|
| `read`          | Read-only file access within the target project.                                               | `allow`            |
| `write`         | Create new files within the target project.                                                    | `ask`              |
| `edit`          | Modify existing files within the target project.                                               | `ask`              |
| `search`        | Code search (graph tools preferred; grep/ripgrep fallback).                                    | `allow`            |
| `shell`         | Execute allowlisted shell commands (check-mode and read-only discovery only).                 | `ask`              |
| `delegate`      | Spawn a phase sub-agent with a full-context task message and await its reply.                   | `allow`            |
| `ask-user`      | Present a question or approval gate to the user.                                               | `allow`            |
| `todo`          | Maintain the orchestrator's task list for the current request.                                 | `allow`            |

Sources: [config/default.yaml](config/default.yaml#L7-L18)

---
### Design Rationale
- **Separation of Concerns**: Abstract capabilities decouple the pipeline logic from runtime-specific tooling. This allows the same workflow to run on **Mistral Vibe** or **Antigravity CLI** without modification.
- **Compliance Alignment**: Default permissions (`ask` for `write`/`edit`/`shell`) enforce **check-mode by default** and **human-in-the-loop** for mutable operations, aligning with the [Segregation of Duties](9-segregation-of-duties-roles-conflicts-and-handoffs) and [Compliance Framework](18-compliance-framework-risk-tier-supervision-and-segregation-of-duties) policies.
- **Extensibility**: New runtimes can be added by creating a new `config/<runtime>.yaml` file that maps the abstract capabilities to runtime-specific tools.

---

## Mistral Vibe Runtime Configuration
The **Mistral Vibe** variant config (`config/mistral-vibe.yaml`) maps abstract capabilities to **Mistral Vibe's built-in tools** and defines **per-tool permissions** and **allowlists**.

### Capability Mappings
| Abstract Capability | Mistral Vibe Tool | Notes                                                                                     |
|---------------------|-------------------|-------------------------------------------------------------------------------------------|
| `read`              | `read_file`       |                                                                                           |
| `write`             | `write_file`      |                                                                                           |
| `edit`              | `edit`            |                                                                                           |
| `search`            | `bash`            | No dedicated search tool; uses `rg`/`grep` via shell.                                    |
| `shell`             | `bash`            |                                                                                           |
| `delegate`          | `agents.spawn`    | Spawns sub-agents with full-context task messages.                                       |
| `ask-user`          | `ask_user_question`|                                                                                           |
| `todo`              | `todo`            |                                                                                           |

Sources: [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L7-L16)

---
### Enabled Tools
Mistral Vibe's **enabled tools** include:
- Core tools: `read_file`, `write_file`, `edit`, `bash`, `todo`, `skill`, `agents.spawn`, `ask_user_question`.
- MCP connectors: `connector_web_search_*`, `codebase_memory_mcp_*`, `context7_*`, `connector_deepwiki_*`, `ansible_*`, `trackboi_*`.

Sources: [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L18-L30)

---
### Permission Policies
Mistral Vibe enforces **granular permissions** for each tool, with **allowlists** for shell commands to restrict mutable operations.

| Tool               | Permission | Allowlist (Subset)                                                                                     |
|--------------------|------------|---------------------------------------------------------------------------------------------------------|
| `read_file`        | `always`   |                                                                                                         |
| `write_file`       | `ask`      |                                                                                                         |
| `edit`             | `ask`      |                                                                                                         |
| `bash`             | `ask`      | `ansible-playbook`, `ansible-lint`, `git`, `ls`, `cat`, `grep`, `rg`, `podman`, `docker`, `python3`, etc. |
| `todo`             | `always`   |                                                                                                         |
| `skill`            | `always`   |                                                                                                         |
| `agents.spawn`     | `always`   |                                                                                                         |
| `ask_user_question`| `always`   |                                                                                                         |
| `ansible_*`        | `ask`      |                                                                                                         |
| `trackboi_*`       | `always`   |                                                                                                         |

**Key Observations**:
- **Shell commands** are restricted to **read-only** and **check-mode** operations (e.g., `ansible-playbook --check`, `ansible-lint`).
- **Mutable operations** (e.g., `write_file`, `edit`) require **explicit approval** (`ask`).
- **MCP tools** (e.g., `codebase-memory`, `context7`) are **ask-gated** to prevent uncontrolled access.

Sources: [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L32-L80)

---
### Subagent Spawn Protocol
- **Tool**: `agents.spawn`
- **Message Protocol**: `"Task card: <card-id>. <Distilled task body.>"`
- **Behavior**: Waits for **child completion** (`wait_for: child_completion`) and reviews output against the **phase gate** before proceeding.

Sources: [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L82-L88)

---
### Runtime-Specific Notes
- **Vibe-only metadata** (e.g., `user-invocable`, `allowed-tools`, `compatibility: Mistral Vibe 3.0+`) is preserved in the variant config and **not** in runtime-neutral `SKILL.md` files.
- **No dedicated search tool**: Code search is performed via `bash` (e.g., `rg`, `grep`).

Sources: [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L90-L95)

---

## Antigravity CLI Runtime Configuration
The **Antigravity CLI** variant config (`config/antigravity-cli.yaml`) maps abstract capabilities to **Antigravity CLI's toolset** and defines **permission rules** using Antigravity's **action-based syntax**.

### Capability Mappings
| Abstract Capability | Antigravity CLI Tool | Notes                                                                                     |
|---------------------|----------------------|-------------------------------------------------------------------------------------------|
| `read`              | `view_file`          | Uses `read_file` permission action for path access.                                      |
| `write`             | `write_to_file`      | Uses `write_file` permission action for path grants.                                     |
| `edit`              | `replace_file_content`|                                                                                           |
| `search`            | `grep_search`        |                                                                                           |
| `shell`             | `run_command`        |                                                                                           |
| `delegate`          | `invoke_subagent`    |                                                                                           |
| `ask-user`          | `ask_permission`     |                                                                                           |
| `todo`              | `run_command`        | No dedicated list tool; task list is maintained via commands/git memos.                  |

Sources: [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L7-L20)

---
### Tools List
Antigravity CLI's **exact tool names** (misspellings will hang the subagent process):
- `view_file`, `write_to_file`, `replace_file_content`, `grep_search`, `run_command`, `invoke_subagent`, `ask_permission`.

Sources: [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L22-L28)

---
### Permission Rules
Antigravity CLI uses **action-based permissions** with **deny > ask > allow** precedence. Rules are defined for:
- **File operations**: `read_file(/)`, `write_file(*)`.
- **Commands**: `command(git status)`, `command(ansible-lint)`, `command(regex:ansible-playbook .* --check)`.
- **MCP tools**: `mcp(codebase-memory/*)`, `mcp(context7/*)`, `mcp(deepwiki/*)`.
- **Denied operations**: `command(rm -rf)`, `command(sudo)`, `write_file(.git/)`, `write_file(/home/*/.ssh)`.

#### Allow Rules (No Approval Required)
| Permission Rule               | Notes                                                                                     |
|--------------------------------|-------------------------------------------------------------------------------------------|
| `read_file(/)`                 | Recursive read in the workspace root.                                                     |
| `command(git status)`          |                                                                                           |
| `command(git diff)`            |                                                                                           |
| `command(git log)`             |                                                                                           |
| `command(ansible-lint)`        | Lint passes run ask-free once approved per target.                                        |
| `command(regex:ansible-playbook .* --syntax-check)` | Syntax checks are allowed.                                                               |
| `command(regex:ansible-playbook .* --check.*)` | Check-mode runs are allowed.                                                             |
| `command(wc)`                  | Modularity budget measurements.                                                           |
| `command(grep)`                |                                                                                           |
| `mcp(codebase-memory/*)`       |                                                                                           |
| `mcp(context7/*)`              |                                                                                           |
| `mcp(deepwiki/*)`              |                                                                                           |

#### Ask Rules (Approval Required)
| Permission Rule               | Notes                                                                                     |
|--------------------------------|-------------------------------------------------------------------------------------------|
| `write_file(*)`                | File writes/edits pause for approval.                                                     |
| `command(*)`                   | Everything not allowlisted pauses.                                                        |
| `mcp(trackboi/*)`              | Board writes allowed for the orchestrator after approval.                                |
| `mcp(ansible/*)`               | Ansible server tools are ask-gated.                                                       |
| `execute_url(*)`               |                                                                                           |
| `read_url(*)`                  |                                                                                           |

#### Deny Rules (Blocked)
| Permission Rule               | Notes                                                                                     |
|--------------------------------|-------------------------------------------------------------------------------------------|
| `command(rm -rf)`              |                                                                                           |
| `command(sudo)`                |                                                                                           |
| `command(regex:ansible-playbook *((?!--check.*).*)$)` | **Real mutation runs** (non-check-mode) are **never allowed** on the host.               |
| `write_file(.git/)`            |                                                                                           |
| `write_file(/home/*/.ssh)`     |                                                                                           |
| `write_file(~)`                |                                                                                           |

Sources: [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L30-L75)

---
### Subagent Spawn Protocol
- **Tool**: `invoke_subagent`
- **Message Protocol**: `"Task card: <card-id>. <Distilled task body.>"`
- **Command Execution Policy**: `sandbox` (restricts subagent operations to a controlled environment).

Sources: [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L29-L30)

---
### Runtime-Specific Notes
- **No dedicated todo tool**: Task lists are maintained via `run_command` (e.g., git memos).
- **Permission syntax**: Uses `action(target)` format (e.g., `read_file(/)`, `command(git status)`).
- **Tool-name verification**: Confirmed against [Context7 `/websites/antigravity_google_cli`](https://context7.com/websites/antigravity_google_cli) docs. Corrections were applied for `edit_file` → `replace_file_content` and `ask_question` → `ask_permission`.

Sources: [MIGRATION.md](MIGRATION.md#L100-L110)

---

## Comparison: Mistral Vibe vs. Antigravity CLI
The table below compares the two runtimes across **capability mappings**, **permission models**, and **key differences**.

| Feature               | Mistral Vibe                                                                 | Antigravity CLI                                                                 |
|-----------------------|-----------------------------------------------------------------------------|---------------------------------------------------------------------------------|
| **Capability Mapping** | Direct tool names (e.g., `read_file`, `write_file`).                       | Direct tool names (e.g., `view_file`, `write_to_file`).                        |
| **Search Tool**       | `bash` (via `rg`/`grep`).                                                   | `grep_search` (dedicated).                                                     |
| **Edit Tool**         | `edit`.                                                                     | `replace_file_content`.                                                        |
| **Delegate Tool**     | `agents.spawn`.                                                             | `invoke_subagent`.                                                             |
| **Ask-User Tool**     | `ask_user_question`.                                                        | `ask_permission`.                                                              |
| **Todo Tool**         | `todo` (dedicated).                                                         | `run_command` (no dedicated tool).                                              |
| **Permission Model**  | Per-tool `permission` + `allowlist` for shell commands.                     | Action-based (`read_file(/)`, `command(git status)`) with `deny > ask > allow`. |
| **Shell Restrictions**| Allowlist for safe commands (e.g., `ansible-playbook --check`).            | Regex-based allow/deny rules (e.g., `command(regex:ansible-playbook .* --check)`). |
| **MCP Tools**         | Ask-gated for most MCP tools (e.g., `codebase_memory_mcp_*`).               | Ask-gated for `mcp(ansible/*)`, `mcp(trackboi/*)`.                              |
| **Subagent Policy**   | `wait_for: child_completion`.                                               | `command_execution_policy: sandbox`.                                           |
| **Default Permission**| `ask` for mutable operations (`write`, `edit`, `shell`).                   | `ask` for mutable operations (`write_file(*)`, `command(*)`).                   |

Sources: [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L1-L110), [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L1-L75)

---
## Default Runtime Behavior
The **default runtime** is **runtime-neutral** and relies on the **abstract capabilities** defined in `config/default.yaml`. The **orchestrator** (`ansible-manager`) uses these capabilities to:
1. **Delegate tasks** to sub-agents (e.g., `ansible-scout`, `ansible-implementer`).
2. **Enforce gates** (e.g., discovery gate, design gate) by verifying outputs.
3. **Control mutable operations** (e.g., `write`, `edit`, `shell`) via **approval gates**.

### Key Defaults
| Capability      | Default Permission | Notes                                                                                     |
|-----------------|--------------------|-------------------------------------------------------------------------------------------|
| `read`          | `allow`            | Read-only operations are always allowed.                                                  |
| `search`        | `allow`            | Code search is always allowed.                                                            |
| `delegate`      | `allow`            | Sub-agent delegation is always allowed.                                                   |
| `ask-user`      | `allow`            | User prompts are always allowed.                                                          |
| `todo`          | `allow`            | Task list maintenance is always allowed.                                                   |
| `write`         | `ask`              | File creation requires approval.                                                          |
| `edit`          | `ask`              | File modification requires approval.                                                       |
| `shell`         | `ask`              | Shell commands require approval (restricted to check-mode and read-only operations).     |

Sources: [config/default.yaml](config/default.yaml#L20-L27)

---
## Integration with the Pipeline
The runtime configurations are **consumed by the pipeline** (`workflows/ansible-manager-pipeline.yaml`) and **sub-agents** (e.g., `agents/ansible-scout/agent.yaml`). The **orchestrator** (`ansible-manager`) uses the **abstract capabilities** to:
1. **Spawn sub-agents** (e.g., `ansible-scout` for discovery, `ansible-implementer` for coding).
2. **Enforce gates** (e.g., discovery gate, design gate) by verifying outputs.
3. **Control mutable operations** (e.g., `write`, `edit`, `shell`) via **approval gates**.

### Example: Discovery Phase
1. **Orchestrator** delegates the `discover` step to `ansible-scout`.
2. **`ansible-scout`** uses:
   - `read` (Mistral Vibe: `read_file` / Antigravity: `view_file`) to inventory the project.
   - `write` (Mistral Vibe: `write_file` / Antigravity: `write_to_file`) to author the **project-conventions skill**.
   - `search` (Mistral Vibe: `bash` / Antigravity: `grep_search`) to analyze code patterns.
3. **Orchestrator** verifies the **project skill** output and advances to the **discovery gate**.

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L10-L20)

---
## Compliance and Segregation of Duties
The runtime configurations **align with the compliance framework** defined in `agent.yaml`:
- **Risk Tier**: `standard` (see [Compliance Framework](18-compliance-framework-risk-tier-supervision-and-segregation-of-duties)).
- **Segregation of Duties**: Roles (`orchestrator`, `maker`, `checker`, `auditor`, `executor`) are assigned to sub-agents, and **conflicts** are enforced (e.g., `maker` cannot also be `checker`).
- **Permission Gates**: Mutable operations (`write`, `edit`, `shell`) require **explicit approval**, enforcing **human-in-the-loop** for critical actions.

### Example: Maker vs. Checker
- **Maker** (e.g., `ansible-implementer`, `ansible-cleaner`):
  - Uses `write`, `edit`, and `shell` (with approval gates).
  - **Never** performs verification or auditing.
- **Checker** (e.g., `ansible-scout`, `ansible-qa`):
  - Uses `read`, `search`, and `delegate`.
  - **Never** modifies implementation files.

Sources: [agent.yaml](agent.yaml#L60-L100)

---
## Migration Notes
The runtime configurations were **migrated from Mistral Vibe** to **OpenGAP** with the following changes:
1. **Tool-name verification**: Confirmed against [Context7 `/mistralai/mistral-vibe`](https://context7.com/mistralai/mistral-vibe) and [Context7 `/websites/antigravity_google_cli`](https://context7.com/websites/antigravity_google_cli).
   - Corrected `edit_file` → `replace_file_content` (Antigravity).
   - Corrected `ask_question` → `ask_permission` (Antigravity).
2. **Spec compliance**: Validated against the **OpenGAP spec** (see [MIGRATION.md](MIGRATION.md#L1-L20)).
3. **Vibe-only metadata**: Moved to variant configs (e.g., `compatibility: Mistral Vibe 3.0+`).

Sources: [MIGRATION.md](MIGRATION.md#L100-L151)

---
## Next Steps
1. **Understand the Pipeline**: Learn how the 6-phase pipeline orchestrates sub-agents in [The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect).
2. **Explore Sub-Agent Responsibilities**: Dive into the roles of each sub-agent in [Sub-Agent Responsibilities: Scout, Specifier, Implementer, Cleaner, Hardener, QA, Architect, and Builder](8-sub-agent-responsibilities-scout-specifier-implementer-cleaner-hardener-qa-architect-and-builder).
3. **Validate Your Setup**: Use `opengap validate` to ensure your runtime configuration is compliant (see [Validation and Testing: Using `opengap validate` and `check_port.py`](5-validation-and-testing-using-opengap-validate-and-check_port-py)).
4. **Review Compliance**: Understand the **risk tier** and **segregation of duties** in [Compliance Framework: Risk Tier, Supervision, and Segregation of Duties](18-compliance-framework-risk-tier-supervision-and-segregation-of-duties).