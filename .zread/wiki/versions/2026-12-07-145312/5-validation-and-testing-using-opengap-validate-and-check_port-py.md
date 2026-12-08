This guide explains how to validate the **ansible-manager** OpenGAP agent definition and verify port integrity using the official `opengap validate` command and the repository's custom `check_port.py` script. These tools ensure compliance with the OpenGAP specification, structural correctness of manifests, and integrity of the migration from Mistral Vibe to the runtime-neutral OpenGAP format.

---

## Overview of Validation Tools

The **ansible-manager** repository provides two complementary validation mechanisms:

| Tool | Purpose | Scope | Runtime |
|------|---------|-------|---------|
| `opengap validate` | Official OpenGAP CLI validator | Schema compliance for manifests, compliance rules, and workflows | Requires OpenGAP CLI installation |
| `check_port.py` | Custom port-integrity checker | 25+ migration facts (names, agents, skills, workflows, variants, docs, vibe baseline) | Python 3 (standard library only) |

**Relationship**: `opengap validate` enforces **specification compliance** (e.g., required fields, enums, schema constraints), while `check_port.py` verifies **migration integrity** (e.g., no old names, all sub-agents present, skill frontmatter correctness, workflow structure). Both are required for a complete validation.
Sources: [README.md](README.md#L52-L58), [scripts/check_port.py](scripts/check_port.py#L1-L25)

---

## Step 1: Validating with `opengap validate`

The `opengap validate` command checks all manifests, compliance configurations, and workflows against the OpenGAP specification. Run it from the repository root.

### Basic Usage

```bash
# Validate the root agent manifest
opengap validate

# Validate a specific sub-agent manifest
opengap validate -d agents/ansible-scout

# Validate all sub-agents (run once per directory)
for agent in agents/*/; do opengap validate -d "$agent"; done

# Validate compliance rules (Segregation of Duties, supervision)
opengap validate --compliance
```

### What `opengap validate` Checks

| Category | Validation Scope | Example Checks |
|----------|------------------|----------------|
| **Manifests** | `agent.yaml` (root + sub-agents) | Required fields (`name`, `description`), valid enums (`supervision.review_cadence`), schema constraints (`delegation.mode`) |
| **Compliance** | `agent.yaml` SoD section | Role definitions, conflict pairs, assignments, handoffs |
| **Workflows** | `workflows/*.yaml` | Structured format (list-form steps), valid `depends_on` references, acyclic graph |
| **Tools/Skills** | `tools/*.yaml`, `skills/*/SKILL.md` | Tool schema, skill frontmatter, capability mappings |

**Key Fixes Applied During Migration**:
- `supervision.review_cadence`: Changed from `per_gate` to `daily` (enum constraint).
- `supervision.escalation_triggers`: Converted to `custom:` entries (oneOf constraint).
- `communications.type`: Changed from `reporting` to `correspondence` (enum constraint).
- SoD `permissions`: Mapped to closed enum (`create|submit|review|approve|reject|execute|audit|report`).
- Tool `implementation`: Added `type: mcp_server` + `url` for MCP-backed tools.
Sources: [MIGRATION.md](MIGRATION.md#L18-L42), [agent.yaml](agent.yaml#L1-L142)

---

## Step 2: Validating with `check_port.py`

The `check_port.py` script verifies **25+ migration facts** that `opengap validate` does not cover. It is the authoritative checker for port integrity.

### Basic Usage

```bash
# Run all checks (recommended)
python3 scripts/check_port.py all

# Run a specific category
python3 scripts/check_port.py names    # Fact 6: No old names, backups, or placeholders
python3 scripts/check_port.py agents   # Facts 4-5: Sub-agent directories and files
python3 scripts/check_port.py skills   # Facts 10-14: SKILL.md shape, references, catalogs
python3 scripts/check_port.py workflows # Fact 8: Structured pipeline + narrative gate
python3 scripts/check_port.py variants # Facts 15-20: Capability mappings in variant configs
python3 scripts/check_port.py docs     # Facts 22-23: MIGRATION.md coverage, README completeness
python3 scripts/check_port.py vibe     # Fact 25: ~/.vibe unchanged vs baseline

# Show help
python3 scripts/check_port.py --help
```

### What `check_port.py` Checks

| Category | Fact # | Validation Scope | Key Checks |
|----------|--------|------------------|------------|
| **Names** | 6, 25 | Repository-wide naming | No `ansible-lead` references (except in `MIGRATION.md`/`check_port.py`), no backup files (`.bak`, `~`), no placeholder text, no non-ansible agents ported |
| **Agents** | 4-5 | Sub-agent structure | 8 sub-agent directories (`ansible-scout`, `ansible-specifier`, ..., `ansible-builder`), each with `agent.yaml`, `SOUL.md`, `RULES.md`, `DUTIES.md`; root files (`agent.yaml`, `SOUL.md`, `RULES.md`, `PROMPT.md`, `AGENTS.md`, `DUTIES.md`) |
| **Skills** | 10-14 | Skill definitions | 5 SKILL.mds (`git-commit`, `sift-graph`, `ansible-patterns-anti-patterns`, `ist-gray-iac-ansible`, `ansible-builder`), valid frontmatter (`name`, `description`), body size (~5 KB), no vibe-only keys, references exist, `sift-graph/output/` absent, `references/` catalogs present |
| **Workflows** | 8 | Pipeline structure | `workflows/ansible-manager-pipeline.yaml` (list-form steps, acyclic `depends_on` graph, all 7 phases in order), `workflows/discovery-gate.md` present |
| **Variants** | 15-20 | Runtime configs | `config/default.yaml`, `config/mistral-vibe.yaml`, `config/antigravity-cli.yaml` all map **8 abstract capabilities** (`read`, `write`, `edit`, `search`, `shell`, `delegate`, `ask-user`, `todo`) to verified tool names; per-tool permissions present |
| **Docs** | 22-23 | Documentation | `MIGRATION.md` maps all source items (9 agent manifests, 9 prompts, 5 skills), `README.md` covers layout, pipeline, variants |
| **Vibe** | 25 | Source integrity | `~/.vibe` unchanged vs baseline checksum (excludes `/logs/`, `/temp/`, `/tmp/`) |
Sources: [scripts/check_port.py](scripts/check_port.py#L1-L25), [scripts/check_port.py](scripts/check_port.py#L80-L472)

---

## Step 3: Understanding the 8 Abstract Capabilities

Both `opengap validate` and `check_port.py` verify that all **8 abstract capabilities** are mapped in the variant configs. These capabilities are the foundation of runtime neutrality.

| Capability | Purpose | Mistral Vibe Tool | Antigravity CLI Tool |
|------------|---------|-------------------|----------------------|
| `read` | Read-only file access | `read_file` | `view_file` |
| `write` | Create new files | `write_file` | `write_to_file` |
| `edit` | Modify existing files | `edit` | `replace_file_content` |
| `search` | Code search | `bash` (via `rg`/`grep`) | `grep_search` |
| `shell` | Execute commands | `bash` | `run_command` |
| `delegate` | Spawn sub-agents | `agents.spawn` | `invoke_subagent` |
| `ask-user` | User prompts | `ask_user_question` | `ask_permission` |
| `todo` | Task management | `todo` | `run_command` (limitation) |
Sources: [config/default.yaml](config/default.yaml#L7-L16), [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L10-L18), [config/antigravity-cli.yaml](config/antigravity-cli.yaml#L10-L18)

---

## Step 4: Common Validation Workflow

Follow this workflow to ensure your **ansible-manager** setup is fully validated:

```mermaid
flowchart TD
    A[Start Validation] --> B[Run opengap validate]
    B -->|Pass| C[Run check_port.py all]
    B -->|Fail| D[Fix schema errors]
    D --> B
    C -->|Pass| E[Validation Complete]
    C -->|Fail| F[Fix port integrity issues]
    F --> C
    E --> G[Proceed to pipeline execution]
    
    style A fill:#ff9,stroke:#333
    style B fill:#9f9,stroke:#333
    style C fill:#9f9,stroke:#333
    style D fill:#f99,stroke:#333
    style E fill:#9f9,stroke:#333
    style F fill:#f99,stroke:#333
    style G fill:#ff9,stroke:#333
```

### Example Validation Session

```bash
# 1. Validate root manifest
$ opengap validate
✓ agent.yaml is valid

# 2. Validate all sub-agents
$ for agent in agents/*/; do echo "Validating $agent"; opengap validate -d "$agent"; done
Validating agents/ansible-scout/
✓ agents/ansible-scout/agent.yaml is valid
... (repeat for all 8 sub-agents)

# 3. Validate compliance
$ opengap validate --compliance
✓ Segregation of Duties configuration is valid

# 4. Run port integrity checks
$ python3 scripts/check_port.py all
[names] fact 6 — no old name, no backups, no placeholders, no unported agents
  ok    no old names, no backup artifacts, no placeholder text
[agents] facts 4-5 — sub-agent directories with all four files
  ok    agents/ansible-scout/ complete (agent.yaml, SOUL.md, RULES.md, DUTIES.md)
  ... (all 8 sub-agents)
[skills] facts 10-14 — SKILL.md shape, bodies, references
  ok    skills/git-commit/SKILL.md valid (1234 B body)
  ... (all 5 skills)
[workflows] fact 8 — structured pipeline + narrative gate
  ok    pipeline list-form steps valid (12 steps, acyclic, phases in order)
[variants] facts 15-20 — both variant configs map all 8 capabilities
  ok    both variants cover all 8 capabilities with verified tool names
[docs] facts 22-23 — MIGRATION map covers every source item; README explains layout
  ok    MIGRATION.md maps all 23 source items; README covers layout/pipeline/variants
[vibe] fact 25 — ~/.vibe unchanged vs baseline
  ok    ~/.vibe unchanged (123 files verified against baseline)
✓ check passed
```

Sources: [README.md](README.md#L52-L58), [scripts/check_port.py](scripts/check_port.py#L450-L472)

---
## Step 5: Troubleshooting Validation Failures

Use this table to diagnose and resolve common validation failures:

| Failure Type | Example Error | Root Cause | Solution |
|--------------|---------------|------------|----------|
| **Schema Violation** | `supervision.review_cadence: 'per_gate' is not a valid enum` | Invalid enum value in `agent.yaml` | Use `daily`, `weekly`, `monthly`, etc. (see [MIGRATION.md](MIGRATION.md#L20)) |
| **Missing Field** | `agent.yaml: missing required field 'name'` | Manifest incomplete | Add the required field (e.g., `name: ansible-manager`) |
| **Old Name Reference** | `path contains 'ansible-lead': agents/ansible-lead-scout` | Old naming not cleaned up | Rename directories/files to use `ansible-manager` or `ansible-<phase>` |
| **Backup Artifact** | `backup artifact staged: some_file.bak` | Backup files committed | Remove `.bak`, `~`, or `#` prefixed files |
| **Placeholder Text** | `placeholder '[your domain]' found in README.md` | Template text not replaced | Replace placeholders with actual values |
| **Missing Sub-Agent** | `missing agents/ansible-scout/` | Sub-agent directory not created | Create the directory with required files (`agent.yaml`, `SOUL.md`, `RULES.md`, `DUTIES.md`) |
| **Invalid SKILL.md** | `skills/git-commit/SKILL.md has no frontmatter` | Missing YAML frontmatter | Add `---` delimited frontmatter with `name` and `description` |
| **Broken Reference** | `skills/sift-graph/SKILL.md references missing path: references/rubric.yaml` | Referenced file does not exist | Create the referenced file or fix the path |
| **Workflow Cycle** | `cycle through 'implement'` | Circular `depends_on` in pipeline | Fix the dependency graph to be acyclic |
| **Missing Capability** | `mistral-vibe.yaml missing capability 'read'` | Capability not mapped | Add the missing capability mapping (see [config/mistral-vibe.yaml](config/mistral-vibe.yaml#L10-L18)) |
| **Unverified Tool** | `mistral-vibe.yaml tool 'edit_file' is not in the verified list` | Tool name not verified | Use the verified tool name (e.g., `edit` for Mistral Vibe) |
| **Vibe Baseline Mismatch** | `files modified in ~/.vibe since baseline: 3` | Source files changed | Restore `~/.vibe` from baseline or update the baseline checksum |
Sources: [scripts/check_port.py](scripts/check_port.py#L80-L472), [MIGRATION.md](MIGRATION.md#L18-L42)

---
## Step 6: Automating Validation in CI/CD

To integrate validation into your workflow, add these commands to your CI/CD pipeline:

```yaml
# Example GitHub Actions workflow
name: Validate ansible-manager
on: [push, pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Install OpenGAP CLI
        run: pip install opengap
      - name: Validate root manifest
        run: opengap validate
      - name: Validate sub-agents
        run: |
          for agent in agents/*/; do
            opengap validate -d "$agent" || exit 1
          done
      - name: Validate compliance
        run: opengap validate --compliance
      - name: Run port integrity checks
        run: python3 scripts/check_port.py all
```

Sources: [README.md](README.md#L52-L58)

---
## Key Files and Their Roles

| File | Role | Validation Scope |
|------|------|------------------|
| [`agent.yaml`](agent.yaml) | Root manifest | Schema compliance, delegation, compliance rules |
| [`agents/<name>/agent.yaml`](agents/ansible-scout/agent.yaml) | Sub-agent manifests | Schema compliance, SoD assignments |
| [`scripts/check_port.py`](scripts/check_port.py) | Port integrity checker | 25+ migration facts (names, agents, skills, workflows, variants, docs, vibe) |
| [`config/default.yaml`](config/default.yaml) | Abstract capabilities | Defines the 8 capabilities all variants must map |
| [`config/mistral-vibe.yaml`](config/mistral-vibe.yaml) | Mistral Vibe variant | Maps capabilities to Vibe tools, defines permissions |
| [`config/antigravity-cli.yaml`](config/antigravity-cli.yaml) | Antigravity CLI variant | Maps capabilities to CLI tools, defines permissions |
| [`workflows/ansible-manager-pipeline.yaml`](workflows/ansible-manager-pipeline.yaml) | Structured pipeline | List-form steps, acyclic `depends_on`, phase order |
| [`MIGRATION.md`](MIGRATION.md) | Migration record | Old→new name map, spec check, trim log |
Sources: [README.md](README.md#L12-L25), [scripts/check_port.py](scripts/check_port.py#L1-L25)

---
## Next Steps

After validating your setup, proceed to:

1. **[Quick Start: Setting Up and Running the Pipeline](2-quick-start-setting-up-and-running-the-pipeline)**
   Learn how to execute the discovery-gated pipeline for your Ansible control repository.

2. **[Configuring Runtimes: Mistral Vibe, Antigravity CLI, and Defaults](3-configuring-runtimes-mistral-vibe-antigravity-cli-and-defaults)**
   Understand how to configure runtime-specific tool mappings and permissions.

3. **[The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect)**
   Dive deeper into the pipeline phases and sub-agent responsibilities.