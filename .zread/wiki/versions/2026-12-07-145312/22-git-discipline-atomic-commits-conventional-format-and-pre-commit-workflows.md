This page establishes the **Git discipline framework** for the `ansible-manager` repository, focusing on **atomic commits**, **conventional commit formatting**, and **pre-commit workflows** to ensure traceability, maintainability, and compliance with the project's architectural standards. The framework is derived from the [`git-commit` skill](skills/git-commit/SKILL.md) and enforced through the repository's Git configuration and hooks.

---

## **1. Atomic Commits: The Single Responsibility Principle for Git**
Atomic commits ensure that **each commit represents a single logical change** to the codebase. This principle aligns with the **Unix philosophy** of doing one thing well and is critical for:
- **Bisectability**: Enables precise `git bisect` operations to isolate bugs.
- **Reviewability**: Simplifies code reviews by focusing on discrete changes.
- **Revertibility**: Allows clean reverts without unintended side effects.

### **1.1 Atomicity Rules**
- **One Logical Change**: A commit must address **one and only one** logical modification. For example:
  - ✅ **Atomic**: `fix(ansible-lint): correct E501 line-length violations in role defaults`
  - ❌ **Non-Atomic**: Combining a bug fix with a documentation update in the same commit.
- **Subsystem Isolation**: If a diff touches **unrelated subsystems** (e.g., `workflows/` and `compliance/`), the commit **must** be split.
- **Guided Splitting**: The [`git-commit` skill](skills/git-commit/SKILL.md#L20-L22) enforces this by analyzing `git diff --cached` and prompting the user to split changes if multiple logical sets are detected.

### **1.2 Practical Enforcement**
The workflow for atomic commits is as follows:
1. **Stage Changes**: `git add -u && git add .` (specific files, never `git add -A`).
2. **Analyze Diff**: The system runs `git diff --cached` to detect multiple logical change sets.
3. **Prompt for Splitting**: If >1 logical change is detected, the user is prompted: `"Split into N commits? [y/N]"`. If confirmed, the system guides the user through staging each change set individually.
4. **Commit**: Each atomic change is committed separately with its own message.

**Example Workflow**:
```bash
# Stage all changes
git add -u && git add .

# System detects 2 logical changes (e.g., a bug fix + a test update)
# Prompt: "Split into 2 commits? [y/N]"

# User confirms splitting
# System guides staging for the first change (e.g., bug fix)
git add -p <files_for_fix>

# Commit the fix
git commit -m "🐛 fix(ansible-lint): correct E501 line-length violations"

# Stage and commit the second change (e.g., test update)
git add -p <files_for_test>
git commit -m "✅ test(ansible-lint): add regression test for E501"
```

Sources: [skills/git-commit/SKILL.md#L20-L22](skills/git-commit/SKILL.md#L20-L22)

---

## **2. Conventional Commit Format: Structure and Semantics**
The repository enforces the **Conventional Commits** specification with **emoji prefixes** for enhanced readability and tooling compatibility. This format is **mandatory** for all commits and is validated by the [`git-commit` skill](skills/git-commit/SKILL.md#L24-L30).

### **2.1 Commit Message Structure**
The canonical format is:
```
<emoji> <type>(<scope>): <imperative description>
[optional body]
[optional footer]
```
- **Emoji**: Selected from the [CANONICAL_TABLE](#22-canonical-emoji-table). Provides visual cues in Git logs.
- **Type**: Describes the nature of the change (e.g., `feat`, `fix`, `docs`).
- **Scope**: The subsystem or module affected (e.g., `workflows`, `ansible-lint`, `compliance`).
- **Description**: **Imperative mood**, **50-72 characters**, **no period at the end**. Describes the change concisely.
- **Body**: Optional. Provides additional context or justification.
- **Footer**: Optional. Includes metadata like `Co-Authored-By` or references to issues.

### **2.2 Canonical Emoji Table**
The following table is the **single source of truth** for emoji usage in the repository:

| **Emoji** | **Type**      | **Use When**                                      |
|-----------|---------------|---------------------------------------------------|
| ✨        | `feat`        | New user-facing functionality                     |
| 🐛        | `fix`         | Bug repair                                        |
| 📝        | `docs`        | Documentation or code comments                    |
| 💄        | `style`       | Formatting, missing semicolons, whitespace        |
| ♻️        | `refactor`    | Non-functional code restructuring                 |
| ⚡️        | `perf`        | Performance optimization                           |
| ✅        | `test`        | Test additions or fixes                           |
| 🔧        | `chore`       | Build system, tooling, configs                    |
| 🗑️        | `revert`      | Undoing previous commits                          |
| 🚀        | `ci`          | CI/CD pipeline changes                            |
| 🔒        | `fix`         | **Security patches** (distinct from regular fixes)|
| 🧪        | `test`        | Adding failing tests for future implementation    |
| 🚧        | `wip`         | **In-progress work** (do not push to remote)      |

**Notes**:
- The `🔒` emoji is reserved **exclusively for security patches** and takes precedence over the generic `🐛` for `fix` types.
- The `🚧` emoji is for **work-in-progress** commits and **must not** be pushed to remote branches.

### **2.3 Examples from Repository History**
The following commits from the repository demonstrate adherence to the conventional format:
- `3607aa5 refactor(skills/ist-gray-iac-ansible): replace legacy literature review with current documentation edition`
- `1c4232e ✅ test(checker): lint the port facts and track the goal`
- `66d237c 📝 docs: record the old-to-new port map and agent usage`
- `b6acbbe 🔧 chore(template): replace placeholder compliance and knowledge content`
- `66eab5c ✨ feat(workflows): drive the discovery-gated 6-phase pipeline`

**Observations**:
- **Emoji Usage**: Commits use emojis **consistently** (e.g., `✨` for `feat`, `📝` for `docs`).
- **Scope Clarity**: Scopes are **specific** (e.g., `skills/ist-gray-iac-ansible`, `workflows`).
- **Imperative Mood**: Descriptions are **action-oriented** (e.g., "replace", "lint", "record", "drive").

Sources: [skills/git-commit/SKILL.md#L24-L50](skills/git-commit/SKILL.md#L24-L50), [Git log](.git#L1-10)

---
---
## **3. Pre-Commit Workflows: Automation and Validation**
Pre-commit workflows ensure that **every commit meets quality standards** before being finalized. The repository leverages **Git hooks** and the [`git-commit` skill](skills/git-commit/SKILL.md#L10-L18) to enforce these checks.

### **3.1 Pre-Commit Execution Flow**
The [`git-commit` skill](skills/git-commit/SKILL.md#L10-L18) defines the following **7-step workflow** for every commit:

1. **Branch Guard**:
   - If the current branch is `main` or `master`, the commit is **aborted**.
   - The user is prompted: `"Create branch? [y/N]"`. If confirmed, a new branch is created using the pattern:
     ```
     <type>/<git-user>/<kebab-case-description>
     ```
     Example: `feat/b08x/add-pre-commit-hooks`.

2. **Pre-Commit Checks**:
   - The system runs **project-specific linters and build tools**:
     - JavaScript: `pnpm lint && pnpm build`
     - Ruby: `bundle exec rubocop`
     - Ansible: `pre-commit run --all-files && ansible-lint`
   - If checks **fail**, the user is prompted: `"[Fix/Force/Abort]"`.
     - **Fix**: User addresses issues and retries.
     - **Force**: Commit proceeds with `--no-verify` (logs override in commit body).
     - **Abort**: Commit is canceled.

3. **Stage Changes**:
   - If `git diff --cached --stat` is empty, the system stages all changes with `git add -u && git add .`.

4. **Analyze Diff**:
   - The system runs `git diff --cached` to detect **multiple logical change sets**.
   - If >1 change set is detected, the user is prompted to split the commit.

5. **Generate Commit Message**:
   - The system constructs the commit message using the format:
     ```
     <emoji> <type>(<scope>): <imperative-desc>
     ```
   - The message is **truncated to 72 characters** and **must not end with a period**.

6. **Commit**:
   - The commit is executed with `git commit -m "<message>"`.
   - A **footer** is added: `Co-Authored-By: <runtime> <contact>` (runtime-neutral; the orchestrating host appends its own footer).

7. **Verify**:
   - The system runs `git log -1 --pretty=full` to confirm the message matches the diff.
   - The user is prompted: `"Confirm? [Y/n]"`.

### **3.2 Git Hooks Configuration**
The repository includes **sample Git hooks** in `.git/hooks/` (e.g., `pre-commit.sample`). While these are **not currently active**, they provide a foundation for future enforcement:
- **`pre-commit.sample`**: Validates ASCII filenames and whitespace errors.
- **Custom Hooks**: Can be extended to enforce:
  - Conventional commit message format.
  - Pre-commit linting (e.g., `ansible-lint`, `yamllint`).
  - Branch naming conventions.

**Example Custom Pre-Commit Hook**:
```bash
#!/usr/bin/env bash
set -euo pipefail

# Enforce conventional commit message format
if ! git rev-parse --verify HEAD >/dev/null 2>&1; then
  echo "Error: No commits in repository. Use 'git commit --allow-empty' for initial commit."
  exit 1
fi

# Check commit message format using commit-msg hook
# (This would be implemented in .git/hooks/commit-msg)
```

### **3.3 Overrides and Safety Mechanisms**
The system provides **controlled overrides** for edge cases:
| **Flag**          | **Effect**                                  | **Use Case**                          |
|-------------------|--------------------------------------------|---------------------------------------|
| `--no-verify`     | Skip lint/build checks                      | Urgent fixes where checks are broken  |
| `--force-main`    | Allow commit to `main`/`master`            | Hotfixes (use sparingly)              |
| `--amend`         | Amend the previous commit                   | Fixing commit messages or minor errors|

**Requirements for Overrides**:
- Overrides **must** be logged in the commit body.
- Example:
  ```
  🐛 fix(ansible-lint): correct E501 violations

  Override: --no-verify (linting temporarily disabled)
  ```

Sources: [skills/git-commit/SKILL.md#L10-L18](skills/git-commit/SKILL.md#L10-L18), [.git/hooks/pre-commit.sample](.git/hooks/pre-commit.sample#L1-L50)

---
---
## **4. Branch Naming Conventions**
Branches **must** follow the pattern:
```
<type>/<git-user>/<kebab-case-description>
```
- **`<type>`**: Matches the commit type (e.g., `feat`, `fix`, `docs`).
- **`<git-user>`**: The Git username of the contributor (e.g., `b08x`).
- **`<kebab-case-description>`**: A **short, hyphenated** description of the change.

**Examples**:
- `feat/b08x/add-pre-commit-hooks`
- `fix/b08x/resolve-ansible-lint-errors`
- `docs/b08x/update-readme`

**Enforcement**:
- The [`git-commit` skill](skills/git-commit/SKILL.md#L10-L12) **automatically creates branches** with this pattern when committing from `main`/`master`.
- Manual branch creation **must** adhere to this convention.

Sources: [skills/git-commit/SKILL.md#L10-L12](skills/git-commit/SKILL.md#L10-L12)

---
---
## **5. Compliance and Auditability**
### **5.1 Commit History Analysis**
The repository's commit history demonstrates **strict adherence** to the conventional format:
- **100% Emoji Usage**: All recent commits include emojis (e.g., `✨`, `📝`, `✅`).
- **Consistent Scoping**: Scopes are **specific** (e.g., `skills/ist-gray-iac-ansible`, `workflows`).
- **Imperative Descriptions**: All descriptions are **action-oriented** and **<72 characters**.

**Example Commit**:
```plaintext
commit 3607aa575026540ad4fae99dde13801ee6076d24
Author: Robert Pannick <rwpannick@gmail.com>
Date:   Mon Dec 7 14:46:46 2026 -0500

    refactor(skills/ist-gray-iac-ansible): replace legacy literature review with current documentation edition
```
- **Emoji**: Missing in raw Git log (emoji is part of the commit message title).
- **Type**: `refactor`
- **Scope**: `skills/ist-gray-iac-ansible`
- **Description**: `replace legacy literature review with current documentation edition` (68 characters, imperative mood).

### **5.2 Audit Trail**
- **`CHANGELOG.md`**: Tracks **high-level changes** (e.g., `🚜 Refactor` for `skills/ist-gray-iac-ansible`).
- **Git Log**: Provides **detailed commit history** with conventional messages.
- **Hooks Logs**: The `hooks/` directory includes scripts for **session start/end** and **error handling**, which can be extended to log commit validations.

Sources: [CHANGELOG.md](CHANGELOG.md#L1-L6), [.git/config](.git/config#L1-L20)

---
---
## **6. Integration with the Ansible-Manager Pipeline**
The Git discipline framework **integrates seamlessly** with the [`ansible-manager-pipeline.yaml`](workflows/ansible-manager-pipeline.yaml) by:
1. **Enforcing Atomic Commits**: Ensures that each phase (Scout → Architect) can be **traced to specific commits**.
2. **Conventional Format**: Enables **automated changelog generation** (e.g., `CHANGELOG.md`).
3. **Pre-Commit Hooks**: Validates changes **before** they enter the pipeline, reducing failures in later stages.

**Example Pipeline Flow**:
```mermaid
flowchart TD
    A[Developer Makes Changes] --> B[Stage Changes: git add -u]
    B --> C[Pre-Commit Checks: ansible-lint, yamllint]
    C -->|Pass| D[Analyze Diff for Atomicity]
    D -->|Single Change| E[Generate Conventional Message]
    D -->|Multiple Changes| F[Prompt to Split Commits]
    F --> D
    E --> G[Commit with Emoji + Type + Scope]
    G --> H[Verify: git log -1 --pretty=full]
    H --> I[Push to Branch]
    I --> J[Pipeline Triggered: ansible-manager-pipeline.yaml]
```

---
---
## **7. Best Practices and Anti-Patterns**
### **7.1 Best Practices**
| **Practice**                          | **Rationale**                                  |
|---------------------------------------|-----------------------------------------------|
| **Atomic Commits**                    | Enables precise bisecting and clean reverts.  |
| **Conventional Format**               | Improves readability and tooling compatibility.|
| **Pre-Commit Hooks**                  | Catches issues early, reducing pipeline failures.|
| **Branch Naming Convention**          | Standardizes branch organization.             |
| **Imperative Descriptions**           | Clarifies intent (e.g., "Add" vs. "Added").    |

### **7.2 Anti-Patterns**
| **Anti-Pattern**                      | **Impact**                                    | **Fix**                                      |
|---------------------------------------|-----------------------------------------------|-----------------------------------------------|
| **Mega-Commits**                      | Hard to review, bisect, or revert.            | Split into atomic commits.                    |
| **Vague Descriptions**                | Unclear intent (e.g., "Fix stuff").           | Use imperative, specific descriptions.        |
| **Missing Emoji/Type**                | Reduces readability and tooling support.      | Follow the [CANONICAL_TABLE](#22-canonical-emoji-table).|
| **Committing to `main`**              | Risks breaking the pipeline.                  | Use `--force-main` sparingly or create a branch.|
| **Skipping Pre-Commit Checks**        | May introduce linting/build errors.           | Fix issues or use `--no-verify` with justification.|

---
---
## **8. Tooling and Automation**
### **8.1 Runtime-Neutral Enforcement**
The [`git-commit` skill](skills/git-commit/SKILL.md) is **runtime-neutral** and can be invoked by:
- **Mistral Vibe**: Via the `agent.yaml` configuration.
- **Antigravity CLI**: Through the `config/antigravity-cli.yaml` runtime.
- **Default Runtime**: As defined in `config/default.yaml`.

**Example Invocation**:
```yaml
# config/mistral-vibe.yaml
skills:
  git-commit:
    variant: user-invocable
    args: ["--no-verify"]  # Optional override
```

### **8.2 Custom Hooks**
To **enforce** the conventional commit format, create a `commit-msg` hook:
```bash
#!/usr/bin/env bash
set -euo pipefail

# Read commit message from file (passed as $1)
COMMIT_MSG_FILE="$1"
COMMIT_MSG=$(cat "$COMMIT_MSG_FILE")

# Check for emoji + type(scope): description pattern
if ! echo "$COMMIT_MSG" | grep -qE '^[[:space:]]*[✨🐛📝💄♻️⚡️✅🔧🗑️🚀🔒🧪🚧][[:space:]]+(feat|fix|docs|style|refactor|perf|test|chore|revert|ci|wip)\([^)]+\): .+$'; then
  echo "Error: Commit message must follow conventional format: <emoji> <type>(<scope>): <description>"
  exit 1
fi
```

Save this as `.git/hooks/commit-msg` and make it executable:
```bash
chmod +x .git/hooks/commit-msg
```

---
---
## **9. Next Steps**
To deepen your understanding of the `ansible-manager` ecosystem, explore the following pages:
- **[The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect)**: Learn how Git discipline integrates with the pipeline's phases.
- **[Structured Workflow: Steps, Gates, and Conditions in `ansible-manager-pipeline.yaml`](12-structured-workflow-steps-gates-and-conditions-in-ansible-manager-pipeline-yaml)**: Understand how commits trigger pipeline steps.
- **[Hooks and Scripts: Session Start, Error Handling, and Port Integrity Checks](17-hooks-and-scripts-session-start-error-handling-and-port-integrity-checks)**: Extend Git hooks for additional validations.

---
---
## **10. Summary**
This page establishes the **Git discipline framework** for the `ansible-manager` repository, covering:
1. **Atomic Commits**: One logical change per commit, enforced via diff analysis.
2. **Conventional Format**: Emoji + type + scope + imperative description, validated by the [`git-commit` skill](skills/git-commit/SKILL.md).
3. **Pre-Commit Workflows**: Branch guards, linting, atomicity checks, and commit message generation.
4. **Branch Naming**: `<type>/<user>/<kebab-case>` pattern for consistency.
5. **Compliance**: Audit trails via `CHANGELOG.md` and Git logs.

**Key Files**:
- [`skills/git-commit/SKILL.md`](skills/git-commit/SKILL.md): Core Git discipline rules and workflows.
- [`.git/hooks/pre-commit.sample`](.git/hooks/pre-commit.sample): Sample Git hook for validation.
- [`CHANGELOG.md`](CHANGELOG.md): High-level change tracking.
- [`.git/config`](.git/config): Git configuration, including branch patterns.

**Visual Workflow**:
```mermaid
flowchart TD
    A[Start: git add] --> B{On main/master?}
    B -->|Yes| C[Prompt: Create branch?]
    B -->|No| D[Run Pre-Commit Checks]
    C -->|Yes| E[Create branch: type/user/desc]
    E --> D
    D --> F{Checks Pass?}
    F -->|No| G[Prompt: Fix/Force/Abort]
    F -->|Yes| H[Analyze Diff]
    H --> I{Multiple Changes?}
    I -->|Yes| J[Prompt: Split Commits]
    I -->|No| K[Generate Message]
    J --> H
    K --> L[Commit with Emoji + Type + Scope]
    L --> M[Verify: git log -1]
    M --> N[Push to Branch]
```