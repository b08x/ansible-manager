This guide provides a **practical, step-by-step introduction** to setting up and running the `ansible-manager` pipeline for any Ansible control repository. It assumes no prior knowledge of the system and focuses on the **minimal viable workflow** to get started, validate the setup, and execute the discovery-gated pipeline.

---

## Prerequisites and System Requirements
The `ansible-manager` pipeline is **runtime-neutral** and supports two primary runtime environments: **Mistral Vibe** and **Antigravity CLI**. Ensure your environment meets the following requirements:

| **Requirement**               | **Mistral Vibe**                          | **Antigravity CLI**                      |
|-------------------------------|------------------------------------------|------------------------------------------|
| **Core Dependency**           | Mistral Vibe 3.0+                        | Antigravity CLI (headless mode)          |
| **Python**                    | 3.10+                                    | 3.10+                                    |
| **Ansible**                   | 2.15+                                    | 2.15+                                    |
| **Git**                       | 2.40+                                    | 2.40+                                    |
| **Optional Tools**            | `ansible-lint`, `molecule`, `pre-commit` | `ansible-lint`, `molecule`, `pre-commit` |
| **MCP Servers**               | `codebase-memory`, `context7`, `deepwiki` | `codebase-memory`, `context7`, `deepwiki` |

**Note**: The pipeline is designed to work with **any Ansible control repository** (e.g., a directory containing `roles/`, `playbooks/`, or `inventory/`). No project-specific configuration is hardcoded.
Sources: [README.md](README.md#L1-L78), [agent.yaml](agent.yaml#L1-L50)

---

## Step 1: Clone and Navigate to the Repository
Begin by cloning the `ansible-manager` repository to your local machine and navigating to its root directory:

```bash
git clone <repository-url> ansible-manager
cd ansible-manager
```

**Verification**:
- Ensure the repository structure matches the [expected layout](#visual-project-structure).
- Confirm the presence of critical files: `agent.yaml`, `README.md`, and `workflows/ansible-manager-pipeline.yaml`.

Sources: [README.md](README.md#L10-L30)

---

## Step 2: Understand the Pipeline Architecture
The `ansible-manager` pipeline follows a **discovery-gated 6-phase workflow**, where each phase is executed by a specialized sub-agent. Below is a high-level overview of the pipeline:

```mermaid
flowchart TD
    A[Start: User Request] --> B[Discovery Gate\nansible-scout]
    B -->|Project Skill Exists?| C{Decision}
    C -->|No| B
    C -->|Yes| D[Phase 1: Specify\nansible-specifier]
    D --> E[Phase 2: Implement\nansible-implementer]
    E --> F[Phase 3: Clean\nansible-cleaner]
    F --> G[Phase 4: Harden\nansible-hardener]
    G --> H[Phase 5: Verify\nansible-qa]
    H --> I[Phase 6: Audit\nansible-architect]
    I --> J[Reconcile\nansible-manager]
    J --> K[End: User Review & Commit]
    
    style B fill:#f9f,stroke:#333
    style D fill:#bbf,stroke:#333
    style E fill:#bbf,stroke:#333
    style F fill:#bbf,stroke:#333
    style G fill:#bbf,stroke:#333
    style H fill:#bbf,stroke:#333
    style I fill:#bbf,stroke:#333
    style J fill:#f96,stroke:#333
```

**Key Concepts**:
- **Discovery Gate (Phase 0)**: The `ansible-scout` sub-agent inventories the target project and authors a **project-conventions skill** (e.g., `.vibe/skills/<project>/SKILL.md`). This step is **mandatory** for new projects or when the project skill is stale.
- **Phase Gates**: Each phase includes a gate that must pass before proceeding. Gates are verified by the orchestrator (`ansible-manager`) and require **human approval** for critical decisions.
- **Sub-Agents**: Specialized agents handle specific tasks (e.g., `ansible-implementer` writes Ansible code, `ansible-qa` runs verification suites).
- **Cross-Cutting Agent**: `ansible-builder` handles execution-environment tasks (e.g., `ansible-builder create/build`) whenever required.

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L1-L85), [workflows/discovery-gate.md](workflows/discovery-gate.md#L1-L40)

---

## Step 3: Configure Your Runtime Environment
The pipeline supports two runtime environments: **Mistral Vibe** and **Antigravity CLI**. Select the configuration that matches your environment.

### Option A: Mistral Vibe
1. **Load the Mistral Vibe Configuration**:
   The `config/mistral-vibe.yaml` file maps abstract capabilities (e.g., `read`, `write`, `delegate`) to Mistral Vibe tools (e.g., `read_file`, `agents.spawn`).
   - Example capability mapping:
     | **Abstract Capability** | **Mistral Vibe Tool**       |
     |-------------------------|-----------------------------|
     | `read`                  | `read_file`                 |
     | `write`                 | `write_file`                |
     | `delegate`              | `agents.spawn`             |
     | `ask-user`              | `ask_user_question`         |

2. **Enable Required Tools**:
   Ensure the following tools are enabled in your Mistral Vibe environment:
   ```yaml
   enabled_tools:
     - read_file
     - write_file
     - edit
     - bash
     - todo
     - skill
     - agents.spawn
     - ask_user_question
     - codebase_memory_mcp_*
     - context7_*
     - deepwiki_*
     - ansible_*
     - trackboi_*
   ```
   Sources: [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L1-L50)

3. **Set Permissions**:
   - **Allow**: `read_file`, `todo`, `skill`, `agents.spawn`, `ask_user_question`
   - **Ask**: `write_file`, `edit`, `bash` (with allowlist for Ansible/Git commands)
   - **Deny**: None (all tools are either allowed or require approval).

   Example allowlist for `bash`:
   ```yaml
   allowlist:
     - ansible-playbook
     - ansible-lint
     - git
     - molecule
     - pre-commit
   ```
   Sources: [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L50-L110)

---

### Option B: Antigravity CLI
1. **Load the Antigravity CLI Configuration**:
   The `config/antigravity-cli.yaml` file maps abstract capabilities to Antigravity CLI tools (e.g., `view_file`, `invoke_subagent`).
   - Example capability mapping:
     | **Abstract Capability** | **Antigravity CLI Tool**   |
     |-------------------------|-----------------------------|
     | `read`                  | `view_file`                 |
     | `write`                 | `write_to_file`             |
     | `delegate`              | `invoke_subagent`           |
     | `ask-user`              | `ask_permission`            |

2. **Enable Required Tools**:
   Ensure the following tools are available:
   ```yaml
   tools:
     - view_file
     - write_to_file
     - replace_file_content
     - grep_search
     - run_command
     - invoke_subagent
     - ask_permission
   ```
   Sources: [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L1-L30)

3. **Set Permissions**:
   - **Allow**: Read-only operations (e.g., `read_file(/)`, `command(git status)`), linting, and syntax checks.
   - **Ask**: File writes, command execution (unless allowlisted), and MCP tool access.
   - **Deny**: Destructive operations (e.g., `rm -rf`, `sudo`), mutation runs (e.g., `ansible-playbook` without `--check`), and writes to sensitive directories (e.g., `.git/`, `.ssh/`).

   Example deny rules:
   ```yaml
   deny:
     - command(rm -rf)
     - command(sudo)
     - command(regex:ansible-playbook *((?!--check.*).*)$)
   ```
   Sources: [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L30-L75)

---
## Step 4: Validate the Setup
Before running the pipeline, validate your setup using the provided tools:

### 1. **OpenGAP Validation**
Run the following commands to validate the agent manifest and compliance:
```bash
opengap validate                     # Validate the root manifest (agent.yaml)
opengap validate -d agents/ansible-scout    # Validate a sub-agent (repeat for all 8 sub-agents)
opengap validate --compliance        # Run compliance and segregation-of-duties checks
```
**Expected Output**:
- All validations should pass without errors.
- Compliance checks should confirm **Segregation of Duties (SoD)** and **supervision rules** are enforced.

Sources: [README.md](README.md#L50-L55)

---

### 2. **Port Integrity Checks**
Run the `check_port.py` script to verify the integrity of the ported repository:
```bash
python3 scripts/check_port.py all
```
**What It Checks**:
| **Category**       | **Description**                                                                 |
|--------------------|---------------------------------------------------------------------------------|
| **Names**          | Ensures no old agent names (e.g., `ansible-lead`) or backup files exist.       |
| **Agents**         | Verifies all 8 sub-agent directories and their required files (`agent.yaml`, `SOUL.md`, etc.). |
| **Skills**         | Validates the 5 runtime-neutral skills (`git-commit`, `sift-graph`, etc.).     |
| **Workflows**      | Confirms the pipeline YAML is structured correctly and acyclic.               |
| **Variants**       | Ensures both runtime configs (`mistral-vibe.yaml`, `antigravity-cli.yaml`) map all abstract capabilities. |
| **Docs**           | Checks for completeness in `MIGRATION.md` and `README.md`.                     |
| **Vibe Integrity** | Verifies the `~/.vibe` directory is unchanged (if applicable).                 |

**Example Output**:
```
[names] fact 6 — no old name, no backups, no placeholders, no unported agents
  ok    no old names, no backup artifacts, no placeholder text
[agents] facts 4-5 — sub-agent directories with all four files
  ok    agents/ansible-scout/ complete (agent.yaml, SOUL.md, RULES.md, DUTIES.md)
  ...
[skills] facts 10-14 — SKILL.md shape, bodies, references
  ok    skills/git-commit/SKILL.md valid frontmatter and body
```
Sources: [scripts/check_port.py](scripts/check_port.py#L1-L200)

---
## Step 5: Run the Pipeline
### Step 5.1: Point Your Runtime to the Repository
Ensure your runtime environment (Mistral Vibe or Antigravity CLI) is pointed to the `ansible-manager` repository root. This allows the orchestrator to access all required files, tools, and configurations.

**Mistral Vibe**:
```bash
# Set the working directory to the ansible-manager root
cd /path/to/ansible-manager
```

**Antigravity CLI**:
```bash
# Configure the Antigravity CLI to use the ansible-manager directory
antigravity config set workspace /path/to/ansible-manager
```

---
### Step 5.2: Initiate the Pipeline
Submit a request to the `ansible-manager` orchestrator. The request should include:
1. **The target project root** (e.g., `/path/to/your-ansible-project`).
2. **The user request** (e.g., "Add a new role to deploy a web server").

**Example Request**:
```plaintext
Request: "Add a new role to deploy a Nginx web server."
Project Root: /home/user/my-ansible-project
```

**What Happens Next**:
1. The orchestrator checks for the **project-conventions skill** (authored by `ansible-scout`).
2. If the skill is missing, the orchestrator delegates to `ansible-scout` to **inventory the project** and author the skill.
3. The orchestrator presents the **Discovery Gate** to the user for review (see [Step 5.3](#step-53-pass-the-discovery-gate)).
4. Once the gate passes, the orchestrator delegates work to the appropriate sub-agent based on the request's phase.

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L10-L30), [workflows/discovery-gate.md](workflows/discovery-gate.md#L1-L20)

---
### Step 5.3: Pass the Discovery Gate
The **Discovery Gate** is the first critical checkpoint in the pipeline. It ensures the project skill exists, reflects the repository, and has been reviewed by the user.

**What the Orchestrator Does**:
1. Presents the **project skill** (authored by `ansible-scout`) for your review.
2. Summarizes the project's conventions (e.g., variable scoping, tags, layer boundaries).
3. Asks for your **explicit approval** to proceed.

**Example Workflow**:
1. The orchestrator displays:
   ```plaintext
   [Discovery Gate] Project Skill Review
   --------------------------------------
   Skill Path: /home/user/my-ansible-project/.vibe/skills/my-ansible-project/SKILL.md
   Project Summary: Ansible control repository with roles for web and db tiers.
   Conventions:
     - Variable Scoping: Tier 1 (role defaults), Tier 2 (group vars)
     - Tags: `deploy`, `configure`, `assert`
     - Assert Discipline: `tasks/assert.yml` in every role
   Gaps:
     - Missing `tasks/assert.yml` in the `web` role.
   Recommendation: Enter Phase 1 (Specify) to design the new Nginx role.
   ```
2. **User Action**: Review the skill and reply with:
   ```plaintext
   Approve: Yes, proceed to Phase 1.
   ```
   or
   ```plaintext
   Reject: The `web` role is missing `tasks/assert.yml`. Re-run discovery.
   ```

**If Approved**:
- The pipeline advances to **Phase 1 (Specify)**, where `ansible-specifier` designs the role/playbook.

**If Rejected**:
- The orchestrator delegates back to `ansible-scout` to **re-discover the project** with your feedback.

Sources: [workflows/discovery-gate.md](workflows/discovery-gate.md#L20-L40)

---
### Step 5.4: Monitor Pipeline Progress
As the pipeline progresses, the orchestrator:
1. **Delegates tasks** to sub-agents (e.g., `ansible-implementer` writes code, `ansible-qa` runs tests).
2. **Verifies evidence** for each phase gate (e.g., `--syntax-check`, `ansible-lint`).
3. **Reconciles results** and presents them to the user for review.

**Example Phase Output**:
```plaintext
[Phase 2: Implement] ansible-implementer
---------------------------------------
Files Created:
  - roles/nginx/tasks/main.yml
  - roles/nginx/handlers/main.yml
  - roles/nginx/defaults/main.yml
Verification Results:
  - ansible-playbook --syntax-check: PASSED
  - ansible-lint: PASSED (skipped: 2, justified: role-specific)
Next Steps: Proceed to Phase 3 (Clean) for refactoring.
```

**User Actions**:
- **Approve**: Allow the pipeline to proceed to the next phase.
- **Reject**: Return the task to the sub-agent with feedback (e.g., "Add `tags: deploy` to the handler").
- **Block**: Pause the pipeline if a critical issue is detected (e.g., a violation of the 15 Ansible patterns).

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L40-L80)

---
## Step 6: Commit Changes (Explicit User Action)
The pipeline **never auto-commits**. After all phases complete and the final **Reconcile** step is reached, the orchestrator presents:
1. A **summary of changes** (files created/modified, verification results).
2. The **impact** (affected hosts, groups, playbooks).
3. The **next steps** (e.g., "Ready for commit").

**Example Reconcile Report**:
```plaintext
[Reconcile] Final Report
-------------------------
What Changed:
  - roles/nginx/ (new role)
  - playbooks/deploy-web.yml (updated)
Verification Results:
  - All gates passed (Discovery, Design, Implement, Clean, Harden, Verify, Audit)
Pattern Compliance:
  - No violations of the 15 Ansible patterns.
Impact:
  - Affects: web-servers group (3 hosts)
Next Steps:
  - Review changes and run `git commit -m "Add Nginx role"` to finalize.
```

**User Action**:
```bash
cd /home/user/my-ansible-project
git add roles/nginx/ playbooks/deploy-web.yml
git commit -m "Add Nginx role"
```

Sources: [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L75-L85), [SOUL.md](SOUL.md#L20-L25)

---
## Visual Project Structure
Below is a **visual representation** of the `ansible-manager` repository structure, highlighting key directories and files:

```mermaid
graph TD
    A[ansible-manager/] --> B[agent.yaml]
    A --> C[README.md]
    A --> D[workflows/]
    A --> E[agents/]
    A --> F[config/]
    A --> G[skills/]
    A --> H[tools/]
    A --> I[scripts/]
    A --> J[compliance/]
    A --> K[hooks/]

    D --> D1[ansible-manager-pipeline.yaml]
    D --> D2[discovery-gate.md]

    E --> E1[ansible-scout/]
    E --> E2[ansible-specifier/]
    E --> E3[ansible-implementer/]
    E --> E4[ansible-cleaner/]
    E --> E5[ansible-hardener/]
    E --> E6[ansible-qa/]
    E --> E7[ansible-architect/]
    E --> E8[ansible-builder/]

    F --> F1[default.yaml]
    F --> F2[mistral-vibe.yaml]
    F --> F3[antigravity-cli.yaml]

    G --> G1[git-commit/]
    G --> G2[sift-graph/]
    G --> G3[ansible-patterns-anti-patterns/]
    G --> G4[ist-gray-iac-ansible/]
    G --> G5[ansible-builder/]

    H --> H1[ansible.yaml]
    H --> H2[codebase-memory.yaml]
    H --> H3[context7.yaml]
    H --> H4[deepwiki.yaml]
    H --> H5[trackboi.yaml]

    I --> I1[check_port.py]

    J --> J1[regulatory-map.yaml]
    J --> J2[risk-assessment.md]
    J --> J3[validation-schedule.yaml]

    K --> K1[hooks.yaml]
    K --> K2[scripts/]

    style A fill:#f9f,stroke:#333
    style D fill:#bbf,stroke:#333
    style E fill:#bbf,stroke:#333
    style F fill:#bbf,stroke:#333
    style G fill:#bbf,stroke:#333
    style H fill:#bbf,stroke:#333
```

---
## Troubleshooting Common Issues
Use the table below to diagnose and resolve common issues when setting up or running the pipeline:

| **Issue**                                      | **Possible Cause**                          | **Solution**                                                                 |
|------------------------------------------------|---------------------------------------------|------------------------------------------------------------------------------|
| `opengap validate` fails                       | Missing or invalid `agent.yaml`             | Check `agent.yaml` for syntax errors and required fields.                  |
| Sub-agent missing (e.g., `ansible-scout`)      | Incorrect repository structure              | Verify all 8 sub-agent directories exist under `agents/`.                  |
| Discovery Gate fails                           | Project skill missing or stale              | Re-run `ansible-scout` to re-discover the project.                          |
| Permission denied for `write_file`            | Runtime permissions not configured          | Update `config/mistral-vibe.yaml` or `config/antigravity-cli.yaml`.        |
| `ansible-lint` not found                      | Missing Ansible tooling                     | Install `ansible-lint` (`pip install ansible-lint`).                        |
| Pipeline stalls at a gate                      | Gate conditions not met                     | Review the sub-agent's output and re-delegate with feedback.               |
| `check_port.py` reports failures               | Port integrity issues (e.g., old names)     | Run `python3 scripts/check_port.py all` and address reported issues.       |

Sources: [README.md](README.md#L50-L78), [scripts/check_port.py](scripts/check_port.py#L1-L100)

---
## Next Steps
After completing this quick start guide, explore the following pages to deepen your understanding of the `ansible-manager` pipeline:

1. **[Configuring Runtimes: Mistral Vibe, Antigravity CLI, and Defaults](3-configuring-runtimes-mistral-vibe-antigravity-cli-and-defaults)**
   Learn how to customize runtime configurations for your environment.

2. **[The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect)**
   Dive deeper into each phase of the pipeline and the responsibilities of sub-agents.

3. **[Validation and Testing: Using `opengap validate` and `check_port.py`](5-validation-and-testing-using-opengap-validate-and-check_port-py)**
   Master validation and testing workflows to ensure pipeline integrity.

4. **[Structured Workflow: Steps, Gates, and Conditions in `ansible-manager-pipeline.yaml`](12-structured-workflow-steps-gates-and-conditions-in-ansible-manager-pipeline-yaml)**
   Understand the structured workflow definition and how to customize it.

---
## Key Takeaways
- The `ansible-manager` pipeline is **runtime-neutral** and supports **Mistral Vibe** and **Antigravity CLI**.
- **Discovery is mandatory**: The `ansible-scout` sub-agent must inventory the project before any other work begins.
- **Gates require human approval**: The orchestrator never auto-advances phases without verification.
- **Never auto-commits**: Changes are only committed on explicit user request.
- **Validation is critical**: Use `opengap validate` and `check_port.py` to ensure setup integrity.