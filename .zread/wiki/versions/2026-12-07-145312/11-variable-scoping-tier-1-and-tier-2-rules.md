` tags as required.

---

<blog>
# Variable Scoping: Tier 1 and Tier 2 Rules

This page defines the **variable scoping framework** for the `ansible-manager` pipeline, which enforces a **two-tiered variable schema** to ensure **predictability, maintainability, and segregation of duties** across roles, playbooks, and inventory layers. The framework is **audited in Phase 6 (Architect)** and **designed in Phase 1 (Specifier)**, with **implementation enforcement** in Phases 2–5. It aligns with the **15 Ansible Design Patterns** and **modularity budgets** to prevent cross-role contamination and hardcoded assumptions.

---

## **Core Principles of Variable Scoping**
The **Tier 1/Tier 2** model is a **contractual boundary** between **global configuration** (user-controlled) and **role-internal logic** (role-author-controlled). It ensures:
1. **User Overridability**: Tier 1 variables are **semantic, unprefixed**, and defined in `group_vars/` or `host_vars/` for end-user customization.
2. **Role Encapsulation**: Tier 2 variables are **role-prefixed** (e.g., `docker_`, `firewall_`) and defined in `defaults/main.yml` (overridable) or `vars/main.yml` (internal).
3. **Registered Variable Isolation**: Registered variables (from task outputs) use a **`_<role>_` prefix** (e.g., `_docker_status_`) to avoid collisions.
4. **No Cross-Role Imports**: Roles **must not** reference internal variables from other roles. Communication happens **only via Tier 1 variables**.

**Architectural Invariant**:
> *"If a variable is prefixed with a role name, it belongs to that role. If it is unprefixed, it is a global contract."*

Sources: [agents/ansible-architect/RULES.md](agents/ansible-architect/RULES.md#L15-L25), [agents/ansible-specifier/RULES.md](agents/ansible-specifier/RULES.md#L8-L12)

---

## **Tier 1: Global (User-Controlled) Variables**
### **Definition**
Tier 1 variables are **unprefixed, semantic names** that define **cross-cutting configuration** for the entire project. They reside in:
- `group_vars/<group>/`
- `host_vars/<host>/`
- `inventory/` (for dynamic groups)

### **Purpose**
- Enable **end-users** to customize behavior **without modifying roles**.
- Serve as the **contractual interface** between playbooks and roles.
- Support **multi-environment deployments** (e.g., `dev`, `prod`).

### **Naming Convention**
| **Category**               | **Example**               | **Location**               | **Overridable?** |
|----------------------------|---------------------------|----------------------------|------------------|
| Environment flags          | `enable_firewall`         | `group_vars/all.yml`       | ✅ Yes           |
| Path configurations        | `app_data_dir`            | `group_vars/dev.yml`       | ✅ Yes           |
| Network settings           | `allowed_ports`           | `group_vars/prod.yml`      | ✅ Yes           |
| Distro-specific overrides  | `package_manager`         | `host_vars/node1.yml`      | ✅ Yes           |

### **Rules**
1. **No Role Prefixes**: Tier 1 variables **must not** start with a role name (e.g., `docker_allowed_ports` is **invalid**).
2. **Semantic Clarity**: Names should describe **what**, not **how** (e.g., `max_connections` instead of `nginx_worker_connections`).
3. **Documented in Project Skill**: The **project-conventions skill** (authored by `ansible-scout`) **must** declare Tier 1 variables and their valid ranges.
4. **Used in Playbooks**: Tier 1 variables are referenced in **playbooks** or **role defaults** (via `default()` filters).

### **Anti-Patterns**
| **Violation**                          | **Example**                          | **Fix**                                  |
|----------------------------------------|--------------------------------------|------------------------------------------|
| Prefixed global variable               | `docker_allowed_ports` in `group_vars` | Rename to `allowed_ports`               |
| Hardcoded values in roles              | `port: 80` in `roles/nginx/tasks/`    | Replace with `{{ http_port }}`          |
| Undocumented Tier 1 variable           | `custom_timeout` without skill entry  | Add to project skill’s variable schema  |

Sources: [agents/ansible-specifier/RULES.md](agents/ansible-specifier/RULES.md#L15-L20), [agents/ansible-architect/RULES.md](agents/ansible-architect/RULES.md#L15-L25)

---
---
## **Tier 2: Role-Scoped Variables**
### **Definition**
Tier 2 variables are **role-prefixed** and define **internal logic** for a specific role. They reside in:
- `roles/<role>/defaults/main.yml` (**overridable**)
- `roles/<role>/vars/main.yml` (**internal-only**)
- `roles/<role>/tasks/*.yml` (**registered variables**)

### **Purpose**
- **Encapsulate role-specific logic** (e.g., `docker_container_name`, `nginx_worker_processes`).
- **Prevent naming collisions** between roles.
- **Enforce modularity** by isolating role internals.

### **Naming Convention**
| **Category**               | **Prefix**               | **Example**                     | **Location**                          | **Overridable?** |
|----------------------------|--------------------------|---------------------------------|---------------------------------------|------------------|
| Role configuration         | `<role>_`                | `docker_container_name`         | `defaults/main.yml`                   | ✅ Yes           |
| Internal data              | `<role>_`                | `nginx_internal_temp_dir`       | `vars/main.yml`                       | ❌ No            |
| Registered variables       | `_<role>_`               | `_docker_container_status_`     | `tasks/*.yml` (via `register:`)       | ❌ No            |

### **Rules**
1. **Prefix Mandatory**: All Tier 2 variables **must** start with the role name (e.g., `docker_`, `firewall_`).
2. **Defaults vs. Vars**:
   - `defaults/main.yml`: **Overridable** by users (e.g., `docker_container_name: "myapp"`).
   - `vars/main.yml`: **Internal-only** (e.g., `docker_internal_config: {...}`).
3. **Registered Variables**: **Must** use `_<role>_` prefix (e.g., `_docker_status_`) to avoid collisions with other roles.
4. **No Cross-Role References**: A role **must not** reference `vars/main.yml` or internal tasks of another role. Use **Tier 1 variables** for inter-role communication.

### **Anti-Patterns**
| **Violation**                          | **Example**                          | **Fix**                                  |
|----------------------------------------|--------------------------------------|------------------------------------------|
| Unprefixed role variable               | `container_name` in `roles/docker/`  | Rename to `docker_container_name`        |
| Cross-role variable reference          | `roles/nginx/tasks/` uses `docker_port` | Replace with Tier 1 `http_port`          |
| Internal data in `defaults/`           | `docker_internal_temp_dir` in `defaults/` | Move to `vars/main.yml`              |
| Missing `_` prefix for registered vars | `docker_status` (registered)          | Rename to `_docker_status_`              |

Sources: [agents/ansible-architect/RULES.md](agents/ansible-architect/RULES.md#L15-L25), [skills/ansible-patterns-anti-patterns/references/patterns.md](skills/ansible-patterns-anti-patterns/references/patterns.md#L300-L320)

---
---
## **Variable Scoping in the Pipeline**
### **Phase 1: Specifier (Design)**
- **Responsibility**: Define the **Tier 1/Tier 2 variable schema** in the **design document**.
- **Output**: A **variable matrix** mapping:
  - Tier 1 variables → `group_vars/` or `host_vars/`.
  - Tier 2 variables → `defaults/main.yml` or `vars/main.yml`.
- **Gate Criteria**:
  - All variables are **explicitly classified** as Tier 1 or Tier 2.
  - No **unprefixed role-scoped** variables.
  - No **prefixed global** variables.

**Example Design Snippet**:
```yaml
variable_schema:
  tier_1:
    - name: allowed_ports
      description: "List of ports to open in the firewall"
      location: group_vars/all.yml
      type: list
    - name: enable_backups
      description: "Enable backup-on-write for templates"
      location: group_vars/all.yml
      type: bool
  tier_2:
    - role: firewall
      variables:
        - name: firewall_default_policy
          description: "Default firewall policy (ACCEPT/DROP)"
          location: roles/firewall/defaults/main.yml
          type: str
    - role: docker
      variables:
        - name: docker_container_name
          description: "Name of the Docker container"
          location: roles/docker/defaults/main.yml
          type: str
        - name: _docker_container_status_
          description: "Registered status of the container"
          location: roles/docker/tasks/main.yml
          type: registered
```

Sources: [agents/ansible-specifier/RULES.md](agents/ansible-specifier/RULES.md#L20-L30), [workflows/ansible-manager-pipeline.yaml](workflows/ansible-manager-pipeline.yaml#L20-L30)

---
### **Phase 2: Implementer (Implementation)**
- **Responsibility**: Implement the **variable schema** in:
  - `group_vars/` / `host_vars/` (Tier 1).
  - `roles/<role>/defaults/main.yml` (Tier 2 overridable).
  - `roles/<role>/vars/main.yml` (Tier 2 internal).
- **Verification**:
  - Run `ansible-lint` to detect **unprefixed role variables**.
  - Use `grep -r "^[a-z_]*:" roles/<role>/vars/` to flag **missing prefixes**.
- **Gate Criteria**:
  - All Tier 2 variables are **prefixed**.
  - All registered variables use `_<role>_` prefix.
  - No **hardcoded values** in tasks (use variables).

Sources: [agents/ansible-implementer/agent.yaml](agents/ansible-implementer/agent.yaml#L1-L32), [agents/ansible-implementer/RULES.md](agents/ansible-implementer/RULES.md#L10-L20)

---
### **Phase 6: Architect (Audit)**
- **Responsibility**: Audit **variable scoping compliance** using:
  ```bash
  # Check for unprefixed role variables
  grep -r "^[a-z_]*:" roles/<role>/vars/ | grep -v "_<role>_" || echo "All Tier 2 vars prefixed"

  # Check for prefixed global variables
  grep -r "<role>_" group_vars/ host_vars/ || echo "No prefixed Tier 1 vars"

  # Check for cross-role imports
  grep -r "roles/" roles/*/tasks/ | grep -v "role:" || echo "No cross-role imports"
  ```
- **Gate Criteria**:
  - **Zero violations** of Tier 1/Tier 2 rules.
  - **No cross-role internal references**.
  - **All registered variables prefixed**.

**Example Audit Report Snippet**:
```
Variable Scoping:
  [PASS] Tier 1: All global variables unprefixed (group_vars/all.yml)
  [PASS] Tier 2: All role variables prefixed (e.g., docker_, firewall_)
  [FAIL] Tier 2: roles/nginx/vars/main.yml contains unprefixed `temp_dir` (L42)
  [PASS] Registered: All registered vars use _<role>_ prefix (e.g., _docker_status_)
  [PASS] Cross-Role: No internal references between roles
```

Sources: [agents/ansible-architect/RULES.md](agents/ansible-architect/RULES.md#L15-L40), [agents/ansible-architect/DUTIES.md](agents/ansible-architect/DUTIES.md#L10-L20)

---
---
## **Visualizing Variable Scoping**
### **Mermaid Diagram: Tier 1 vs. Tier 2 Flow**
```mermaid
flowchart TD
    A[User] -->|Defines| B[group_vars/all.yml]
    B -->|Tier 1: Unprefixed| C[Playbook]
    C -->|Passes| D[Role 1]
    C -->|Passes| E[Role 2]
    D -->|Tier 2: Prefixed| F[roles/role1/defaults/main.yml]
    D -->|Tier 2: Prefixed| G[roles/role1/vars/main.yml]
    E -->|Tier 2: Prefixed| H[roles/role2/defaults/main.yml]
    E -->|Tier 2: Prefixed| I[roles/role2/vars/main.yml]
    
    style B fill:#9f9,stroke:#333
    style F fill:#bbf,stroke:#333
    style G fill:#bbf,stroke:#333
    style H fill:#bbf,stroke:#333
    style I fill:#bbf,stroke:#333
```

**Legend**:
- **Green (Tier 1)**: Global, user-controlled variables.
- **Blue (Tier 2)**: Role-scoped, prefixed variables.

---
### **Variable Scoping Decision Tree**
```mermaid
flowchart TD
    A[Variable Needed?] -->|Yes| B{Is it user-configurable?}
    B -->|Yes| C[Tier 1: Unprefixed in group_vars/]
    B -->|No| D{Is it role-specific?}
    D -->|Yes| E[Tier 2: Prefixed in defaults/ or vars/]
    D -->|No| F[ERROR: Must be Tier 1 or Tier 2]
    E --> G{Is it overridable?}
    G -->|Yes| H[defaults/main.yml]
    G -->|No| I[vars/main.yml]
    C --> J{Is it registered?}
    J -->|Yes| K[ERROR: Registered vars must be _<role>_]
    J -->|No| L[Valid Tier 1]
```

---
---
## **Common Pitfalls and Fixes**
### **1. defaults/vars Inversion**
| **Problem**                          | **Example**                          | **Fix**                                  |
|--------------------------------------|--------------------------------------|------------------------------------------|
| Overridable config in `vars/main.yml` | `docker_container_name` in `vars/`   | Move to `defaults/main.yml`              |
| Internal data in `defaults/main.yml` | `docker_internal_temp_dir` in `defaults/` | Move to `vars/main.yml`              |

**Verification Command**:
```bash
# Check for inversion in a role
grep -l "overridable" roles/<role>/vars/main.yml && echo "INVERSION: Move to defaults/"
```

Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md](skills/ansible-patterns-anti-patterns/references/patterns.md#L320-L340)

---
### **2. Dialect Mixing in Feature Flags**
| **Problem**                          | **Example**                          | **Fix**                                  |
|--------------------------------------|--------------------------------------|------------------------------------------|
| Mixed `var|bool` and `var|default(false)|bool` | `enable_feature|bool` vs `enable_feature|default(false)|bool` | Standardize on `var|default(false)|bool == True` |

**Verification Command**:
```bash
grep -r "when.*|bool" roles/<role>/tasks/ | grep -v "default(false)" || echo "Dialect mixing detected"
```

Sources: [skills/ansible-patterns-anti-patterns/references/patterns.md](skills/ansible-patterns-anti-patterns/references/patterns.md#L200-L220)

---
### **3. Hardcoded Values in Tasks**
| **Problem**                          | **Example**                          | **Fix**                                  |
|--------------------------------------|--------------------------------------|------------------------------------------|
| Hardcoded port in `firewall.yml`     | `port: 80`                           | Replace with `{{ http_port }}`          |
| Hardcoded path in `docker.yml`       | `dest: /opt/app`                     | Replace with `{{ app_data_dir }}`       |

**Verification Command**:
```bash
grep -r "port:\|dest:\|path:" roles/<role>/tasks/ | grep -v "{{" || echo "Hardcoded values detected"
```

Sources: [agents/ansible-architect/RULES.md](agents/ansible-architect/RULES.md#L30-L40)

---
---
## **Compliance and Segregation of Duties**
### **Who Enforces Variable Scoping?**
| **Phase**               | **Agent**               | **Role**               | **Responsibility**                          |
|-------------------------|-------------------------|------------------------|---------------------------------------------|
| Design                  | `ansible-specifier`     | Maker                  | Define Tier 1/Tier 2 schema in design doc.   |
| Implementation          | `ansible-implementer`   | Maker                  | Implement variables per schema.             |
| Refactoring             | `ansible-cleaner`       | Maker                  | Fix scoping violations (e.g., inversion).   |
| Hardening               | `ansible-hardener`      | Maker                  | Ensure no hardcoded values.                 |
| Verification            | `ansible-qa`            | Checker                | Run linting and check-mode tests.           |
| Audit                   | `ansible-architect`     | Auditor                | Verify compliance and report violations.    |

### **Segregation of Duties (SoD) Rules**
- **Makers (`ansible-specifier`, `ansible-implementer`, `ansible-cleaner`, `ansible-hardener`)**:
  - **Cannot** hold `checker` or `auditor` roles.
  - **Must** follow the **project skill’s scoping rules**.
- **Checkers (`ansible-scout`, `ansible-qa`)**:
  - **Cannot** hold `maker` or `executor` roles.
  - **Must** verify scoping compliance **independently**.
- **Auditors (`ansible-architect`)**:
  - **Cannot** hold `maker` or `executor` roles.
  - **Must** audit **all 15 patterns**, including variable scoping.

Sources: [DUTIES.md](DUTIES.md#L1-L43), [agents/ansible-architect/agent.yaml](agents/ansible-architect/agent.yaml#L15-L31)

---
---
## **Verification Checklist**
Use this checklist to **manually verify** variable scoping compliance in a role or playbook:

| **Check**                          | **Command**                          | **Expected Result**                          |
|------------------------------------|--------------------------------------|---------------------------------------------|
| Tier 1 variables unprefixed        | `grep -r "^[a-z_]*:" group_vars/ host_vars/` | No role-prefixed variables.                 |
| Tier 2 variables prefixed          | `grep -r "^[a-z_]*:" roles/<role>/vars/ roles/<role>/defaults/` | All variables start with `<role>_`. |
| Registered variables prefixed      | `grep -r "register:" roles/<role>/tasks/ | grep "_<role>_"` | All registered vars use `_<role>_`. |
| No cross-role imports              | `grep -r "roles/" roles/*/tasks/`     | No references to other roles’ internals.   |
| No hardcoded values                | `grep -r "port:\|dest:\|path:" roles/<role>/tasks/ | grep -v "{{"` | No hardcoded values. |
| defaults/vars inversion            | `grep -l "overridable" roles/<role>/vars/main.yml` | No false positives. |
| Feature flag dialect consistency   | `grep -r "when.*|bool" roles/<role>/tasks/` | All use `default(false)|bool == True`. |

Sources: [agents/ansible-architect/RULES.md](agents/ansible-architect/RULES.md#L30-L50)

---
---
## **Next Steps**
To deepen your understanding of **variable scoping** and its role in the `ansible-manager` ecosystem, explore these related pages:
- **[The Discovery-Gated 6-Phase Pipeline: Scout to Architect](6-the-discovery-gated-6-phase-pipeline-scout-to-architect)**: Learn how variable scoping is enforced across phases.
- **[Role of the Orchestrator: Delegation, Evidence Verification, and Reconciliation](7-role-of-the-orchestrator-delegation-evidence-verification-and-reconciliation)**: Understand how the orchestrator ensures scoping compliance.
- **[Segregation of Duties: Roles, Conflicts, and Handoffs](9-segregation-of-duties-roles-conflicts-and-handoffs)**: Dive deeper into the SoD framework and its enforcement.
- **[Modularity Budgets and the 15 Ansible Design Patterns](10-modularity-budgets-and-the-15-ansible-design-patterns)**: Explore how variable scoping interacts with modularity limits.