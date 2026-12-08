This page establishes the **architectural constraints** and **recognition patterns** for Ansible roles and playbooks in the `ansible-manager` pipeline. It defines how **modularity budgets** (adapted from Sandi Metz's OOP rules) translate to Ansible constructs, and catalogs the **15 design patterns** that govern role structure, task organization, and variable scoping. These patterns are enforced by the **ansible-architect** (Phase 6) and **ansible-cleaner** (Phase 3) agents, and are audited via the [`ansible-patterns-anti-patterns`](skills/ansible-patterns-anti-patterns/SKILL.md) skill.

---

## Modularity Budgets: OOP Rules Translated to Ansible

The **modularity budgets** adapt Sandi Metz's object-oriented design principles to Ansible's declarative model. They serve as **hard constraints** for role and task design, ensuring maintainability, testability, and cognitive manageability.

| **OOP Rule**               | **Ansible Budget**                                                                                     | **Rationale**                                                                                     | **Enforcement**                                                                                     |
|----------------------------|--------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------|
| **Class ≤ 100 lines**      | **Task file ≤ 100 lines** (≤ 10 tasks); split with `import_tasks` grouped by sub-component              | Prevents monolithic task files; enforces decomposition into logical units.                       | Audited by `ansible-architect`; violations block Phase 6 approval.                                |
| **Method ≤ 5 lines**       | **Task ≤ 5 lines** of operational logic; use native modules + `loop`, never inline `shell` scripts   | Encourages use of Ansible modules over custom scripts; improves readability and idempotency.     | Linted via `ansible-lint`; flagged in `ansible-qa` (Phase 5).                                      |
| **≤ 4 parameters**         | **≤ 4 module arguments** per task; behavior lives in `defaults/main.yml` lists                          | Reduces complexity by externalizing configuration; avoids "argument walls."                       | Checked in `ansible-cleaner` (Phase 3) and `ansible-hardener` (Phase 4).                           |
| **Controller = 1 object**  | **Entry playbook imports one primary role**; no raw tasks in root playbooks                            | Ensures playbooks act as composers, not implementers; roles encapsulate logic.                    | Validated in `ansible-specifier` (Phase 1) and `ansible-architect` (Phase 6).                     |

**Key Insight**: These budgets are **non-negotiable** for roles in the pipeline. Violations are treated as **architectural debt** and must be resolved before proceeding to later phases.
Sources: [skills/ansible-patterns-anti-patterns/SKILL.md#L28-L35](skills/ansible-patterns-anti-patterns/SKILL.md#L28-L35)

---

## The 15 Ansible Design Patterns

The **15 patterns** are **recognition templates** for auditing and authoring Ansible roles. Each pattern addresses a specific concern in role design, from task organization to variable scoping. Below, they are grouped by their **primary purpose** for clarity.

---

### **1. Task Organization Patterns**
These patterns govern how tasks are structured and decomposed within roles.

#### **Pattern 1: Task Dispatcher**
**Purpose**: Decompose a role into composable subtask files, enabling selective execution and clearer logic separation.
**Canonical Form**:
```yaml
# tasks/main.yml
- import_tasks: subtask.yml
  when: feature_flag|default(false)|bool == True
  tags: ['feature']
```
**Variants**:
| Variant               | Guard                          | Example Roles       |
|-----------------------|--------------------------------|---------------------|
| Explicit bool         | `var|default(false)|bool == True` | llmops, libvirt     |
| Bare boolean          | `var|bool`                      | nas, applications   |
| Defined check         | `var is defined`               | common, desktop     |
| Boolean variable      | `var|bool` in `group_vars`      | workstation         |

**Anti-Pattern**: Mixing dialects (e.g., `default(false)|bool` and `is defined`) in the same role. **Fix**: Standardize on one dialect per role, preferably `var|default(false)|bool == True`.
**Audit Check**: Every `import_tasks` must have a `when` guard and at least one tag.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L10-L25](skills/ansible-patterns-anti-patterns/references/patterns.md#L10-L25)

---

#### **Pattern 2: Data-Driven Directories**
**Purpose**: Create directories from a definitions list with overridable defaults, reducing duplication.
**Canonical Form**:
```yaml
- file:
    dest: "{{ item.dest }}"
    state: directory
    owner: "{{ item.owner | default(some_default_owner) }}"
    group: "{{ item.group | default(some_default_group) }}"
    mode: "{{ item.mode | default(some_default_mode) }}"
    recurse: "{{ item.recurse | default(some_default_recurse) }}"
  with_items: "{{ definitions_list }}"
```
**Anti-Pattern**: Copy-pasting the filter chain with inconsistent variable prefixes (e.g., `root_directory_default_*` vs `home_directory_default_*`).
**Fix**: Extract a reusable variable namespace or use a shared `defaults/main.yml`.
**Roles Using This**: `common`, `user`, `llmops`, `theme`.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L27-L40](skills/ansible-patterns-anti-patterns/references/patterns.md#L27-L40)

---
#### **Pattern 3: Distro-Switching**
**Purpose**: Handle multi-distribution support cleanly.
**Dialects**:
| Dialect | Mechanism                                      | When to Use                          |
|---------|------------------------------------------------|--------------------------------------|
| A       | `include_vars: file: vars/{{ ansible_distribution }}.yml` | Different variable sets per distro   |
| B       | `when: ansible_distribution == 'X'`            | Different tasks per distro           |
| C       | Combined (A + B)                                | Variables **and** tasks differ       |

**Anti-Pattern**: Using dialect B with hardcoded package lists in `main.yml` (e.g., `docker`, `libvirt`, `python`).
**Fix**: Move package lists to `vars/Archlinux.yml`, `vars/AlmaLinux.yml`, etc.
**Rule of Thumb**: If a role has >2 `when: ansible_distribution ==` blocks, switch to `include_vars`.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L42-L55](skills/ansible-patterns-anti-patterns/references/patterns.md#L42-L55)

---
#### **Pattern 9: Block-as-Unit**
**Purpose**: Group related tasks with shared guards (e.g., `become`, `when`, `ignore_errors`).
**Canonical Form**:
```yaml
- block:
    - name: task 1
      ...
    - name: task 2
      ...
  become: False
  ignore_errors: "{{ ansible_check_mode }}"
  when: ansible_distribution == 'X'
```
**Common Block Guards**:
| Guard               | Purpose                          | Example Roles               |
|---------------------|----------------------------------|-----------------------------|
| `become: False`     | Non-root deployment              | llmops, docker, desktop     |
| `ignore_errors`     | Check mode safety                | user                        |
| `check_mode: False` | Always run (even in `--check`)   | full.yml pre-flight         |
| `when: distro`      | Distro-specific packages         | docker, libvirt, python     |

**Anti-Pattern**: Scattering `become: False` or `when` conditions across individual tasks instead of grouping them.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L140-L155](skills/ansible-patterns-anti-patterns/references/patterns.md#L140-L155)

---
### **2. Variable and Configuration Patterns**
These patterns ensure variables are scoped, overridable, and consistently structured.

#### **Pattern 11: Feature Flags**
**Purpose**: Gate optional features behind boolean variables.
**Dialects**:
| Dialect               | Syntax                          | Example Roles       |
|-----------------------|---------------------------------|---------------------|
| Explicit bool         | `var|default(false)|bool == True` | llmops, libvirt     |
| Bare boolean          | `var|bool`                      | applications, nas   |
| Defined check         | `var is defined`               | common, desktop     |
| Boolean variable      | `var|bool` in `group_vars`      | workstation         |

**Anti-Pattern**: Mixing dialects in the same role (e.g., `default(false)|bool` and `is defined`).
**Fix**: Standardize on `var|default(false)|bool == True` for explicitness.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L198-L210](skills/ansible-patterns-anti-patterns/references/patterns.md#L198-L210)

---
#### **Pattern 15: Data-Driven Firewall**
**Purpose**: Manage firewall ports from variable lists, not hardcoded values.
**Canonical Form**:
```yaml
- firewalld:
    port: "{{ item }}"
    state: enabled
    permanent: yes
  with_items: "{{ allowed_ports }}"
```
**Anti-Pattern**: Hardcoding port lists in playbooks (e.g., `llmops.yml` has 12 hardcoded entries).
**Fix**: Move ports to `group_vars/all.yml` or role `defaults/main.yml`.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L240-L250](skills/ansible-patterns-anti-patterns/references/patterns.md#L240-L250)

---
#### **Modularity Budget: Variable Scoping (Tier 1 vs Tier 2)**
While **Tier 1/Tier 2 variable scoping** is detailed in [Variable Scoping: Tier 1 and Tier 2 Rules](11-variable-scoping-tier-1-and-tier-2-rules), the **modularity budget** enforces:
- **Tier 1 (Global)**: Unprefixed variables (e.g., `allowed_ports`) for project-wide defaults.
- **Tier 2 (Role-Specific)**: Role-prefixed variables (e.g., `docker_allowed_ports`) for role-specific overrides.
**Anti-Pattern**: Inverting `defaults/main.yml` and `vars/main.yml` (e.g., putting internal data in `defaults/`).
**Fix**: Move overridable config to `defaults/main.yml`; move internal-only data to `vars/main.yml`.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L280-L290](skills/ansible-patterns-anti-patterns/references/patterns.md#L280-L290)

---
### **3. Deployment and Lifecycle Patterns**
These patterns govern how services and containers are deployed.

#### **Pattern 4: Git + Template + Compose**
**Purpose**: Deploy containerized services with a full lifecycle.
**Canonical Form**:
```yaml
- block:
    - git: (clone repo)
    - template: (Dockerfile, docker-compose.yml, .env)
    - docker_compose: (stop → absent → create)
  become: False
```
**Deployment Completeness Tiers**:
| Tier               | Actions                          | Example Services               |
|--------------------|----------------------------------|--------------------------------|
| Full lifecycle     | clone → template → stop → create | flowise, chromadb              |
| Clone + template   | clone → template (no lifecycle)  | agenta, wavjourney             |
| Clone only         | clone (no template, no start)    | agnai, llmstack, anythingllm   |

**Anti-Pattern**: **Tier 3 (clone-only)** — the service is never started.
**Fix**: Add `template` and `docker_compose` tasks to complete the lifecycle.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L57-L75](skills/ansible-patterns-anti-patterns/references/patterns.md#L57-L75)

---
#### **Pattern 5: Pre-flight Check**
**Purpose**: Detect hardware/environment capabilities before roles execute.
**Canonical Form**:
```yaml
- block:
    - shell: (detect capability)
      register: result
    - set_fact: (set variable based on result)
  check_mode: False
  tags: always
```
**Anti-Pattern**: Only using pre-flight checks in `full.yml` but not in `base.yml` or `workstation.yml`.
**Fix**: Ensure all playbooks that use the roles include the pre-flight checks.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L77-L90](skills/ansible-patterns-anti-patterns/references/patterns.md#L77-L90)

---
### **4. Playbook and Role Composition Patterns**
These patterns define how playbooks and roles are structured and layered.

#### **Pattern 6: Role Composition (Playbook Stacking)**
**Purpose**: Layer playbooks to build system capability incrementally.
**Canonical Structure**:
```
base.yml:        OS layer (user → distro → common → network → audio → docker → libvirt → python → ruby)
workstation.yml: Desktop layer (desktop → theme → applications)
full.yml:        Union of all layers
llmops.yml:      Application layer (pre_tasks → llmops)
```
**Anti-Pattern**: Duplicating role lists across playbooks instead of composing them.
**Fix**: Use `include_playbook` (if supported) or manually sync role lists.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L92-L105](skills/ansible-patterns-anti-patterns/references/patterns.md#L92-L105)

---
#### **Pattern 7: Tag-as-Select**
**Purpose**: Enable selective execution of tasks and subtask groups.
**Canonical Form**:
```yaml
- import_tasks: file: firewall.yml
  tags: ['firewall']
```
**Convention**: Role name = primary tag.
**Anti-Pattern**: Missing tags on any task.
**Fix**: Ensure every `import_tasks`, `template`, `copy`, and `file` task has at least one tag.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L107-L120](skills/ansible-patterns-anti-patterns/references/patterns.md#L107-L120)

---
### **5. Safety and Idempotency Patterns**
These patterns ensure safe, idempotent, and auditable execution.

#### **Pattern 8: Backup-on-Write**
**Purpose**: Preserve previous file state before overwriting.
**Canonical Form**:
```yaml
template:
  src: ...
  dest: ...
  backup: True
```
**Rule**: Every `template` and `copy` task that writes to a config file must have `backup: True` or `backup: yes`.
**Anti-Pattern**: Inconsistent use (e.g., `backup: True` vs `backup: yes` vs missing).
**Fix**: Standardize on `backup: True`.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L122-L135](skills/ansible-patterns-anti-patterns/references/patterns.md#L122-L135)

---
#### **Pattern 10: Environment Injection**
**Purpose**: Set environment variables for all tasks in a playbook.
**Canonical Form**:
```yaml
environment:
  PATH: "{{ ansible_env.PATH }}:/sbin:/bin:{{ path|join(':') }}"
  PKG_CONFIG_PATH: "/usr/share/pkgconfig:/usr/lib/pkgconfig:/usr/local/lib/pkgconfig"
  ZSH: "/usr/local/share/oh-my-zsh"
  DISPLAY: ":0"
```
**Anti-Pattern**: Copy-pasting the same `environment:` block across playbooks.
**Fix**: Extract to a shared vars file (e.g., `group_vars/all.yml`).
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L157-L170](skills/ansible-patterns-anti-patterns/references/patterns.md#L157-L170)

---
#### **Pattern 12: Post-task Lifecycle**
**Purpose**: Run cleanup, reboot, or firewall rules **after all roles complete**.
**Canonical Form**:
```yaml
post_tasks:
  - name: Cleanup
    script: "/usr/local/bin/cleanup.sh"
    when: cleanup is defined
  - name: Reboot host
    reboot:
    async: 1
    poll: 0
    ignore_errors: True
    when: reboot is defined
```
**Anti-Pattern**: Using `post_tasks` for firewall rules (e.g., `llmops.yml`).
**Fix**: Move firewall configuration to a dedicated role.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L212-L225](skills/ansible-patterns-anti-patterns/references/patterns.md#L212-L225)

---
#### **Pattern 13: Debug-as-Progress-Indicator**
**Purpose**: Print a message at role entry for log readability.
**Canonical Form**:
```yaml
- name: Starting docker tasks
  debug:
    msg: "Starting docker tasks"
```
**Anti-Pattern**: Inconsistent adoption (some roles have it, others don’t).
**Fix**: Standardize: either **all roles** have a debug entry message or **none** do.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L227-L235](skills/ansible-patterns-anti-patterns/references/patterns.md#L227-L235)

---
#### **Pattern 14: Handler Notification**
**Purpose**: Trigger service restarts on config changes.
**Canonical Form**:
```yaml
# In task:
template:
  src: sshd_config.j2
  dest: /etc/ssh/sshd_config
  backup: True
  notify: restart sshd

# In handlers/main.yml:
- name: restart sshd
  systemd:
    name: sshd
    state: restarted
```
**Anti-Pattern**: **Dead handlers** — handlers defined but never notified (e.g., `reload firewalld` in `llmops`).
**Fix**: Remove unused handlers or add `notify` to relevant tasks.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L237-L250](skills/ansible-patterns-anti-patterns/references/patterns.md#L237-L250)

---
## Per-Role Violation Matrix
The **violation matrix** tracks which roles comply with or violate each of the 15 patterns. This matrix is used by the **ansible-architect** (Phase 6) to audit roles and by the **ansible-cleaner** (Phase 3) to prioritize refactoring.

| **Role**       | **1** | **2** | **3** | **4** | **5** | **6** | **7** | **8** | **9** | **10** | **11** | **12** | **13** | **14** | **15** | **defs/vars** |
|----------------|-------|-------|-------|-------|-------|-------|-------|-------|-------|-------|--------|--------|--------|--------|--------|---------------|
| user           | ✅    | ✅    | —     | —     | —     | ✅    | ✅    | ⚠️    | ✅    | —     | ✅     | —      | ❌     | ❌     | —      | ❌            |
| distro         | ✅    | —     | ✅    | —     | —     | ✅    | ✅    | —     | —     | —     | —      | —      | ❌     | ❌     | —      | ⚠️            |
| common         | ✅    | ✅    | —     | —     | —     | ✅    | ✅    | ✅    | —     | —     | ✅     | —      | ❌     | ✅     | —      | ✅            |
| network        | ✅    | —     | —     | —     | —     | ✅    | ✅    | —     | —     | —     | —      | —      | ✅     | ✅     | —      | ⚠️            |
| audio          | ✅    | —     | ⚠️    | —     | —     | ✅    | ✅    | —     | ✅    | —     | —      | —      | ✅     | ✅     | —      | ✅            |
| docker         | ✅    | —     | ⚠️    | —     | —     | ✅    | ✅    | ✅    | ✅    | —     | ✅     | —      | ✅     | ✅     | —      | ✅            |
| libvirt        | ✅    | —     | ⚠️    | —     | —     | ✅    | ✅    | ✅    | ✅    | —     | ✅     | —      | ✅     | ❌     | —      | ⚠️            |
| python         | —     | —     | ⚠️    | —     | —     | ✅    | ✅    | —     | ✅    | —     | —      | —      | ❌     | ❌     | —      | —             |
| shell          | ✅    | —     | —     | —     | —     | ✅    | ✅    | —     | —     | —     | —      | —      | ❌     | ❌     | —      | —             |
| desktop        | ✅    | —     | ✅    | —     | —     | ✅    | ✅    | ✅    | ✅    | —     | ✅     | —      | ❌     | ✅     | —      | ✅            |
| theme          | ✅    | ✅    | ✅    | —     | —     | ✅    | ✅    | ✅    | ✅    | —     | —      | —      | ❌     | ❌     | —      | ✅            |
| applications   | ✅    | —     | ✅    | —     | —     | ✅    | ✅    | —     | ✅    | —     | ✅     | —      | ✅     | ❌     | —      | ✅            |
| nas            | ✅    | —     | —     | —     | —     | —     | ✅    | —     | —     | —     | ⚠️     | —      | ❌     | ❌     | —      | ⚠️            |
| llmops         | ✅    | —     | ⚠️    | ⚠️    | —     | ✅    | ✅    | ✅    | ✅    | —     | ✅     | —      | ❌     | ❌     | ⚠️     | ❌            |

**Column Key**:
1=Dispatcher, 2=DataDirs, 3=DistroSwitch, 4=Git+Tmpl, 5=PreFlight, 6=Composition, 7=Tags, 8=Backup, 9=Block, 10=EnvInj, 11=Flags, 12=PostTask, 13=Debug, 14=Handler, 15=Firewall, defs/vars=Defaults/Vars Inversion.
**Symbols**: ✅ = Compliant, ⚠️ = Partial, ❌ = Violated, — = Not Applicable.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L260-L280](skills/ansible-patterns-anti-patterns/references/patterns.md#L260-L280)

---
## Most Common Violations (Ranked by Frequency)
The **ansible-cleaner** (Phase 3) and **ansible-architect** (Phase 6) use this ranking to prioritize fixes.

| **#** | **Violation**                          | **Roles Affected** | **Fix**                                                                                     |
|-------|----------------------------------------|--------------------|---------------------------------------------------------------------------------------------|
| 1     | No debug entry message                 | 10/15              | Add `debug: msg: "Starting X tasks"` to every role or remove from all.                       |
| 2     | No handlers file                       | 8/15               | Create `handlers/main.yml` or remove unused handler definitions.                            |
| 3     | defaults/vars inversion                | user, llmops       | Move overridable config to `defaults/main.yml`; move internal data to `vars/main.yml`.     |
| 4     | Distro-switching with hardcoded lists  | docker, libvirt    | Move package lists to `vars/{{ distro }}.yml`.                                              |
| 5     | Feature flag dialect mixing            | nas, llmops        | Standardize on `var|default(false)|bool == True`.                                           |
| 6     | Dead handler                           | llmops             | Remove `reload firewalld` or add `notify` to firewall tasks.                                |
| 7     | Incomplete deployment                  | llmops             | Add `template` + `docker_compose` lifecycle to clone-only services.                         |
| 8     | Hardcoded firewall ports               | llmops             | Move ports to `group_vars` or role defaults.                                                |

Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L282-L295](skills/ansible-patterns-anti-patterns/references/patterns.md#L282-L295)

---
## Verification Checklist
Use this checklist to audit a role for compliance with the 15 patterns and modularity budgets. Each item includes a **measurable check** (e.g., grep, `wc -l`, or lint command).

- [ ] Every `import_tasks` has a `tags` list.
- [ ] Every `template`/`copy` has `backup: True`.
- [ ] `defaults/main.yml` contains overridable config; `vars/main.yml` contains internal-only data.
- [ ] Distro-switching uses a consistent dialect across all tasks in the role.
- [ ] Feature flags use consistent syntax (`default(false)|bool == True` or `is defined`, not both).
- [ ] No handlers are defined without a corresponding `notify`.
- [ ] No `post_tasks` in playbooks do work that belongs in a role.
- [ ] Container deployments include a full lifecycle (clone → template → start).
- [ ] Debug entry message exists (or is consistently absent across all roles).
- [ ] Firewall ports are variable-driven, not hardcoded.
- [ ] `environment:` blocks are shared, not copy-pasted.
- [ ] `group: devops` or other group references are declared in `defaults/` or validated.
Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md#L297-L310](skills/ansible-patterns-anti-patterns/references/patterns.md#L297-L310)

---
## Pattern Relationships and Dependencies
The 15 patterns are **not independent**; they form a **cohesive system** where violations in one area often cascade into others. The diagram below illustrates the **dependencies and interactions** between patterns.

```mermaid
graph TD
    A[Task Dispatcher] --> B[Tag-as-Select]
    A --> C[Block-as-Unit]
    B --> D[Handler Notification]
    C --> E[Distro-Switching]
    E --> F[Data-Driven Dirs]
    F --> G[Data-Driven Firewall]
    G --> H[Backup-on-Write]
    H --> I[Feature Flags]
    I --> J[Environment Injection]
    J --> K[Pre-flight Check]
    K --> L[Role Composition]
    L --> M[Post-task Lifecycle]
    M --> N[Debug-as-Progress]
    N --> O[Git+Template+Compose]
    O --> P[Modularity Budgets]
```

**Key Insights**:
1. **Task Dispatcher (1)** is the foundation for **Tag-as-Select (7)** and **Block-as-Unit (9)**.
2. **Distro-Switching (3)** and **Data-Driven Dirs (2)** rely on **Feature Flags (11)** for conditional logic.
3. **Data-Driven Firewall (15)** and **Backup-on-Write (8)** are **safety-critical** patterns that depend on **variable scoping** (Tier 1/Tier 2).
4. **Modularity Budgets** underpin all patterns by enforcing **size and complexity constraints**.

---
## Pipeline Integration: How Patterns Are Enforced
The **ansible-manager pipeline** enforces the 15 patterns and modularity budgets across **6 phases**, with **gates** at each transition. Below is a **phase-by-phase breakdown** of how patterns are validated.

| **Phase** | **Agent**            | **Pattern Enforcement**                                                                                     | **Gate**                                                                                     |
|-----------|----------------------|-------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|
| 1         | ansible-specifier    | Designs roles/playbooks with **Task Dispatcher (1)**, **Tag-as-Select (7)**, **Data-Driven Firewall (15)**. | Design must include **Tier 1/Tier 2 variable schema** and **Gherkin acceptance criteria**.   |
| 2         | ansible-implementer  | Implements **all 15 patterns** in code (tags, backups, handlers, etc.).                                      | Code must pass **syntax-check**, `--tags assert --check`, and **ansible-lint**.             |
| 3         | ansible-cleaner      | Refactors against **15 patterns** and **modularity budgets**; fixes violations (e.g., dead handlers).       | Refactor report must show **no violations** or **justified exceptions**.                     |
| 4         | ansible-hardener     | Adds **Pre-flight Checks (5)**, verifies **idempotency**, enforces **firewall co-location**.                 | Hardening report must confirm **all safety patterns** (8, 10, 15) are compliant.             |
| 5         | ansible-qa           | Runs **full verification suite** (lint, `--check --diff`, molecule, pre-commit).                            | QA verdict must be **READY FOR PHASE 6**.                                                   |
| 6         | ansible-architect    | Audits against **15 patterns**, **modularity budgets**, **variable scoping**, **tag coverage**.             | Audit report must show **no critical violations**; tracking documents updated.               |

**Critical Path**: The **ansible-architect** (Phase 6) acts as the **final gatekeeper**, ensuring all patterns and budgets are respected before reconciliation.
Sources: [workflows/ansible-manager-pipeline.yaml#L1-L85](workflows/ansible-manager-pipeline.yaml#L1-L85)

---
## Anti-Patterns and Their Impact
Anti-patterns are **violations of the 15 patterns** that introduce **technical debt**, **reduced maintainability**, or **runtime failures**. Below are the **most damaging anti-patterns** and their consequences.

| **Anti-Pattern**               | **Impact**                                                                                     | **Pattern Violated**               | **Fix**                                                                                     |
|--------------------------------|-------------------------------------------------------------------------------------------------|------------------------------------|---------------------------------------------------------------------------------------------|
| Dead handlers                  | Unused code; misleading audit trails.                                                          | Handler Notification (14)          | Remove or add `notify`.                                                                     |
| Hardcoded firewall ports       | Inflexible; breaks in multi-environment deployments.                                            | Data-Driven Firewall (15)          | Move to `group_vars` or role defaults.                                                      |
| Clone-only deployments         | Services never start; broken deployments.                                                       | Git+Template+Compose (4)           | Add `template` + `docker_compose` lifecycle.                                                 |
| defaults/vars inversion        | Users cannot override config without forking.                                                 | Modularity Budgets                 | Move overridable config to `defaults/main.yml`.                                             |
| Dialect mixing (feature flags) | Inconsistent behavior; hard to debug.                                                           | Feature Flags (11)                | Standardize on `var|default(false)|bool == True`.                                           |
| Missing debug entry messages   | Poor observability; hard to trace execution.                                                   | Debug-as-Progress (13)            | Add `debug: msg` to all roles or remove from all.                                           |
| Copy-pasted environment blocks | Duplication; drift between playbooks.                                                          | Environment Injection (10)        | Extract to `group_vars/all.yml`.                                                             |

---
## Practical Guidance: Applying the Patterns
### **For New Roles**
1. **Start with the Task Dispatcher (1)**: Decompose the role into subtask files (e.g., `tasks/install.yml`, `tasks/configure.yml`).
2. **Add Tags (7)**: Ensure every `import_tasks` and task has at least one tag (role name as primary tag).
3. **Use Data-Driven Dirs (2)**: For directory creation, use a definitions list with overridable defaults.
4. **Enforce Backup-on-Write (8)**: Add `backup: True` to all `template`/`copy` tasks.
5. **Group with Blocks (9)**: Use `block` to group related tasks with shared guards (e.g., `become: False`).
6. **Standardize Feature Flags (11)**: Use `var|default(false)|bool == True` for all conditional features.
7. **Add Handlers (14)**: Define handlers for all services that need restarting; ensure every handler is notified.

### **For Existing Roles**
1. **Audit with the Violation Matrix**: Use the [per-role matrix](#per-role-violation-matrix) to identify violations.
2. **Prioritize Fixes**: Address the [most common violations](#most-common-violations-ranked-by-frequency) first.
3. **Refactor Incrementally**: Focus on one pattern at a time (e.g., fix all `backup: True` omissions before tackling handlers).
4. **Validate with Checklist**: Use the [verification checklist](#verification-checklist) to confirm fixes.

---
## Next Steps
- **For Design Principles**: Proceed to [Variable Scoping: Tier 1 and Tier 2 Rules](11-variable-scoping-tier-1-and-tier-2-rules) to understand how variables are structured and scoped across roles and playbooks.
- **For Pipeline Workflow**: Explore [The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect) to see how these patterns are enforced across the pipeline.
- **For Role Responsibilities**: Review [Sub-Agent Responsibilities: Scout, Specifier, Implementer, Cleaner, Hardener, QA, Architect, and Builder](8-sub-agent-responsibilities-scout-specifier-implementer-cleaner-hardener-qa-architect-and-builder) to understand which agent enforces which patterns.