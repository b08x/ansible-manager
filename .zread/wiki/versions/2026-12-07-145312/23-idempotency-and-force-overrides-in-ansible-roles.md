This page defines the **idempotency contract** for Ansible roles in the `ansible-manager` pipeline, focusing on how to design tasks that are safe to re-run while providing explicit **force overrides** for controlled mutations. It targets intermediate developers who need to ensure their roles are both resilient and controllable in production environments.

---

## Core Principle: Idempotency as a Contract

Idempotency in Ansible means that **re-running a playbook produces the same system state without unintended side effects**. This is achieved by:
- Using **skip-if-present guards** (e.g., `when: not foo_already_installed`) to avoid redundant mutations.
- Providing **force override variables** (e.g., `*_force_install`) to allow controlled re-execution when necessary.

**Why it matters**: Without idempotency, repeated playbook runs can cause:
- Unnecessary service restarts (downtime).
- Configuration drift (e.g., overwriting user modifications).
- Resource exhaustion (e.g., re-creating containers or downloading files).

Sources: [RULES.md](RULES.md#L15-L20), [agents/ansible-hardener/RULES.md](agents/ansible-hardener/RULES.md#L20-L25)

---

## The Skip-If-Present Guard Pattern

### Canonical Form
Every task that could mutate the system **must** include a guard to skip if the desired state already exists. The guard should:
1. Check for the **current state** (e.g., file exists, package installed, service running).
2. Use a **registered variable** or **Ansible fact** to avoid re-computing state.

```yaml
# GOOD: Skip if already installed
- name: Install foo package
  ansible.builtin.package:
    name: foo
    state: present
  when: not foo_already_installed | default(false) | bool
  tags: ['foo', 'install']
```

**Key Rules**:
- The guard variable (e.g., `foo_already_installed`) must be **registered** earlier in the playbook or derived from Ansible facts.
- The guard must be **explicit** and **testable** in `--check` mode.

Sources: [agents/ansible-implementer/RULES.md](agents/ansible-implementer/RULES.md#L10-L15), [agents/ansible-hardener/RULES.md](agents/ansible-hardener/RULES.md#L20-L25)

---

## Force Override Variables: Controlled Mutations

### Purpose
Force overrides allow **explicit re-execution** of idempotent tasks when the desired state must be re-applied (e.g., re-installing a package, re-templating a config file). They are **never enabled by default** and must be **opt-in** via variables.

### Naming Convention
Force overrides follow the pattern:
```
<role>_force_<action> | default(false) | bool
```
- **Prefix**: Role name (e.g., `docker_force_install`).
- **Action**: The task being overridden (e.g., `install`, `configure`, `restart`).
- **Type**: Boolean (`| bool` filter ensures strict boolean evaluation).

### Implementation Pattern
Combine the skip guard with the force override using **OR logic**:
```yaml
when: not foo_already_installed or foo_force_install | default(false) | bool
```

**Example**:
```yaml
# tasks/install_foo.yml
- name: Check if foo is installed
  ansible.builtin.command: foo --version
  register: foo_version
  changed_when: false
  ignore_errors: true
  tags: ['foo', 'check']

- name: Set foo_already_installed fact
  ansible.builtin.set_fact:
    foo_already_installed: "{{ foo_version.rc == 0 }}"

- name: Install foo
  ansible.builtin.package:
    name: foo
    state: present
  when: not foo_already_installed or foo_force_install | default(false) | bool
  tags: ['foo', 'install']
```

### Where to Define Overrides
Force overrides **must** be defined in:
- **`defaults/main.yml`**: For user-facing overrides (e.g., `foo_force_install: false`).
- **Never in `vars/main.yml`**: This file is for internal role data, not user overrides.

Sources: [agents/ansible-implementer/RULES.md](agents/ansible-implementer/RULES.md#L10-L15), [agents/ansible-hardener/RULES.md](agents/ansible-hardener/RULES.md#L20-L25)

---

## Idempotency in Common Task Types

### 1. Package Installation
**Guard**: Check if the package is already installed.
**Override**: `<role>_force_install`.

```yaml
- name: Install nginx
  ansible.builtin.package:
    name: nginx
    state: present
  when: not nginx_installed or nginx_force_install | default(false) | bool
  tags: ['nginx', 'install']
```

**Verification**:
```bash
ansible-playbook playbook.yml --tags "nginx" --check --diff
```

Sources: [agents/ansible-hardener/RULES.md](agents/ansible-hardener/RULES.md#L20-L25)

---

### 2. File/Templates
**Guard**: Check if the file exists and matches the desired state (e.g., checksum, content).
**Override**: `<role>_force_template`.

```yaml
- name: Deploy nginx config
  ansible.builtin.template:
    src: nginx.conf.j2
    dest: /etc/nginx/nginx.conf
    backup: true
  when: not nginx_config_stat.stat.exists or nginx_force_template | default(false) | bool
  tags: ['nginx', 'config']
```

**Note**: Always use `backup: true` for config files to preserve previous versions.

Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md](skills/ansible-patterns-anti-patterns/references/patterns.md#L80-L90), [agents/ansible-implementer/RULES.md](agents/ansible-implementer/RULES.md#L10-L15)

---

### 3. Service Management
**Guard**: Check if the service is already running/enabled.
**Override**: `<role>_force_restart`.

```yaml
- name: Ensure nginx is running
  ansible.builtin.service:
    name: nginx
    state: started
    enabled: true
  when: not nginx_service_stat.stat.exists or nginx_force_restart | default(false) | bool
  tags: ['nginx', 'service']
```

Sources: [agents/ansible-hardener/RULES.md](agents/ansible-hardener/RULES.md#L20-L25)

---
### 4. Container Deployments
**Guard**: Check if the container exists and matches the desired image/state.
**Override**: `<role>_force_recreate`.

```yaml
- name: Deploy app container
  community.docker.docker_container:
    name: app
    image: app:latest
    state: started
    recreate: "{{ app_force_recreate | default(false) | bool }}"
  when: not app_container_exists or app_force_recreate | default(false) | bool
  tags: ['app', 'container']
```

**Note**: Use the module's native `recreate` parameter where available, but still include the `when` guard for consistency.

Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md](skills/ansible-patterns-anti-patterns/references/patterns.md#L40-L60)

---
## Force Override Anti-Patterns

| **Anti-Pattern** | **Problem** | **Fix** |
|------------------|-------------|---------|
| **Hardcoded `true`** | `force_install: true` in `defaults/main.yml` | Default to `false`; let users opt-in. |
| **No guard** | Missing `when` clause for skip-if-present | Add a guard (e.g., `when: not foo_installed`). |
| **Inconsistent naming** | `force_install`, `forceReinstall`, `reinstall` | Standardize on `<role>_force_<action>`. |
| **No `default(false)`** | Missing default value | Always use `| default(false) | bool`. |
| **No `bool` filter** | `force_install | default(false)` without `| bool` | Add `| bool` to ensure strict boolean evaluation. |
| **Override in `vars/`** | Defining overrides in `vars/main.yml` | Move to `defaults/main.yml`. |

Sources: [agents/ansible-hardener/RULES.md](agents/ansible-hardener/RULES.md#L20-L40), [skills/ansible-patterns-anti-patterns/references/patterns.md](skills/ansible-patterns-anti-patterns/references/patterns.md#L300-L320)

---
## Verification Workflow

### 1. Check Mode Validation
Run the playbook in `--check` mode to verify idempotency:
```bash
ansible-playbook playbook.yml --check --diff
```
- **Expected**: No changes reported (green).
- **Actual changes**: Investigate tasks that report `changed: true` in check mode.

### 2. Force Override Testing
Test force overrides by explicitly setting the variable:
```bash
ansible-playbook playbook.yml -e "foo_force_install=true" --check --diff
```
- **Expected**: Tasks with the override should report `changed: true` (yellow in `--diff`).
- **Actual**: If no changes are reported, the override is not working.

### 3. Idempotency Gate
The `ansible-hardener` phase enforces idempotency checks:
- Every skip-if-present guard **must** have a corresponding `*_force_install` override.
- All tasks **must** pass `--check --diff` with no unintended changes.

**Gate Criteria**:
- [ ] Every skip guard has a `*_force_install` override.
- [ ] `ansible-playbook --check --diff` reports no unintended changes.
- [ ] Force overrides are defined in `defaults/main.yml`.

Sources: [agents/ansible-hardener/RULES.md](agents/ansible-hardener/RULES.md#L30-L45), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L40-L50)

---
## Integration with Other Patterns

### 1. **Task Dispatcher Pattern**
Force overrides work seamlessly with the **Task Dispatcher Pattern** (Pattern 1). Include the override in the `when` guard of the dispatcher:
```yaml
# tasks/main.yml
- import_tasks: install.yml
  when: not foo_installed or foo_force_install | default(false) | bool
  tags: ['foo', 'install']
```

Sources: [skills/ansible-patterns-anti-patterns/SKILL.md](skills/ansible-patterns-anti-patterns/SKILL.md#L10-L20)

---
### 2. **Feature Flags**
Force overrides are a type of **feature flag** (Pattern 11). Use the same dialect:
```yaml
when: foo_feature_enabled | default(false) | bool or foo_force_install | default(false) | bool
```

Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md](skills/ansible-patterns-anti-patterns/references/patterns.md#L200-L220)

---
### 3. **Handler Notification**
Force overrides can trigger handlers (Pattern 14). Example:
```yaml
- name: Template nginx config
  ansible.builtin.template:
    src: nginx.conf.j2
    dest: /etc/nginx/nginx.conf
    backup: true
  when: not nginx_config_stat.stat.exists or nginx_force_template | default(false) | bool
  notify: restart nginx
```

Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md](skills/ansible-patterns-anti-patterns/references/patterns.md#L280-L300)

---
## Common Pitfalls and Fixes

| **Pitfall** | **Symptom** | **Fix** |
|-------------|-------------|---------|
| **Missing guard** | Task runs every time, even if state is correct. | Add a `when` guard (e.g., `when: not foo_installed`). |
| **Override not working** | Task doesn't re-run when `*_force_install=true`. | Check the `when` clause logic (use `or`, not `and`). |
| **Override in wrong file** | Users can't override the variable. | Move the override to `defaults/main.yml`. |
| **No `bool` filter** | Override fails with `TypeError`. | Add `| bool` to the variable. |
| **Hardcoded `true`** | Task always runs. | Default to `false` in `defaults/main.yml`. |
| **Inconsistent naming** | Confusion about which override to use. | Standardize on `<role>_force_<action>`. |

Sources: [.zread/wiki/drafts/14-error-handling-gate-failures-blockers-and-stale-project-facts.md](.zread/wiki/drafts/14-error-handling-gate-failures-blockers-and-stale-project-facts.md#L80-L100)

---
## Visualizing Idempotency and Force Overrides

### Task Execution Flow
```mermaid
flowchart TD
    A[Task Starts] --> B{Skip Guard: not foo_installed?}
    B -->|Yes| C[Run Task]
    B -->|No| D{Force Override: foo_force_install?}
    D -->|Yes| C
    D -->|No| E[Skip Task]
    C --> F[Task Ends]
    E --> F
```

### Force Override Lifecycle
```mermaid
flowchart TD
    A[User Sets Override] --> B[ansible-playbook -e 'foo_force_install=true']
    B --> C[Task Guard Evaluates]
    C --> D{not foo_installed or foo_force_install?}
    D -->|Yes| E[Re-Run Task]
    D -->|No| F[Skip Task]
    E --> G[Apply Changes]
```

---
## Next Steps

To deepen your understanding of idempotency and force overrides:
- Review the **15 Ansible Design Patterns** in [Modularity Budgets and the 15 Ansible Design Patterns](10-modularity-budgets-and-the-15-ansible-design-patterns).
- Explore **variable scoping rules** in [Variable Scoping: Tier 1 and Tier 2 Rules](11-variable-scoping-tier-1-and-tier-2-rules).
- Learn about **pre-flight assertions** in the `ansible-hardener` phase, which validate idempotency guards: [Role of the Orchestrator: Delegation, Evidence Verification, and Reconciliation](7-role-of-the-orchestrator-delegation-evidence-verification-and-reconciliation).
- Understand how idempotency fits into the **pipeline workflow** in [Structured Workflow: Steps, Gates, and Conditions in `ansible-manager-pipeline.yaml`](12-structured-workflow-steps-gates-and-conditions-in-ansible-manager-pipeline-yaml).