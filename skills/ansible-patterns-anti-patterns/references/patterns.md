# The 7 Essential Patterns — Full Catalog

On-demand reference for the `ansible-patterns-anti-patterns` skill. Load this file when a phase needs worked examples, best practices, or anti-patterns for a specific pattern; the SKILL.md index carries only the one-line summaries.

**Version:** 2.0.0 — aligned with ist-gray-iac-ansible (verified December 2026).
**Primary source:** ist-gray-iac-ansible skill (current documentation edition).

---

## Pattern 1: Role Composition
**Purpose:** Layer playbooks to build up system capability using roles.

**Alignment:** ist-gray-iac-ansible R1, R3, PB1
- Use roles to group related tasks; one responsibility per role; separate top-level playbooks by tier

```yaml
# base.yml - OS layer
- name: Base system configuration
  hosts: all
  become: true
  roles: [user, distro, common, network]

# workstation.yml - Desktop layer
- name: Workstation configuration
  hosts: workstations
  become: true
  roles: [desktop, theme, applications]

# full.yml - Complete system
- name: Full system provisioning
  import_playbook: base.yml
  import_playbook: workstation.yml
```

**Best practices:** each role does one thing; dependencies compose stacks, not accretion; avoid kitchen-sink "common" roles; playbooks orchestrate, business logic belongs in roles.
**Anti-pattern:** duplicating role lists across playbooks without synchronization.

---

## Pattern 2: Tag-as-Select
**Purpose:** Enable selective execution of tasks and roles using tags.

**Alignment:** ist-gray-iac-ansible PB8
- Use tags for execution control; never for control flow or conditional logic (use `when:`)

```yaml
# Convention: role name = primary tag
- name: Configure firewall
  import_role:
    name: firewall
  tags: ['firewall', 'security']

ansible-playbook playbooks/workstation.yml --tags "firewall,desktop"
```

**Best practices:** every `import_tasks`, `template`, `copy`, and `file` task has at least one tag; primary tag = role name; tag `pre_tasks`, `post_tasks`, and role dependencies (they are subject to tag filtering).
**Anti-pattern:** using tags for conditional logic.

---

## Pattern 3: Block-as-Unit
**Purpose:** Group related tasks with shared error handling, conditions, or privilege escalation.

**Alignment:** ist-gray-iac-ansible PB3, T5, T10

```yaml
- name: Install and configure NVIDIA drivers
  block:
    - name: Install NVIDIA driver package
      ansible.builtin.dnf: { name: nvidia-driver, state: present }
      become: true
    - name: Configure CUDA
      ansible.builtin.template: { src: cuda.conf.j2, dest: /etc/cuda.conf }
      become: true
  rescue:
    - name: Handle installation failure
      ansible.builtin.debug:
        msg: "NVIDIA driver installation failed on {{ inventory_hostname }}"
  always:
    - name: Clean up temporary files
      ansible.builtin.file: { path: /tmp/nvidia-install, state: absent }
      become: true
```

**Common block guards:** `become: true/false` (privilege scope); `check_mode: false` (always run); `when: ansible_facts['distribution'] == 'Fedora'` (distro-specific); `ignore_errors: true` (sparingly — prefer `failed_when`).
**Anti-pattern:** blanket `ignore_errors: yes` on individual tasks.

---

## Pattern 4: Conditional Feature Flags
**Purpose:** Gate optional features behind variables with one consistent dialect.

**Alignment:** ist-gray-iac-ansible V1, V3
**Project standard dialect:** `var | default(false) | bool`

```yaml
# roles/feature/defaults/main.yml (overridable)
feature_enabled: false
feature_mode: "standard"

# roles/feature/tasks/main.yml
- name: Configure feature
  import_tasks: configure.yml
  when: feature_enabled | default(false) | bool
```

**Best practices:** pick one dialect per role; overridable config in `defaults/main.yml`; fixed internal data in `vars/main.yml`.
**Anti-pattern:** mixing dialects (`var | bool`, `var is defined`, `var | default(false) | bool`) in the same role or codebase.

---

## Pattern 5: Handler Notification
**Purpose:** Trigger service restarts on configuration changes.

**Alignment:** ist-gray-iac-ansible T6

```yaml
# tasks: template with backup notifies the handler
- name: Configure nginx
  ansible.builtin.template:
    src: nginx.conf.j2
    dest: /etc/nginx/nginx.conf
    backup: true
  notify: restart nginx

# handlers/main.yml
- name: restart nginx
  ansible.builtin.systemd: { name: nginx, state: restarted }
  listen: "restart nginx"
```

**Best practices:** handlers run at end of play; notifications are buffered; use `listen` groups instead of chaining handlers; `flush_handlers` forces immediate execution.
**Anti-patterns:** dead handlers (declared but never notified) — remove them; chained handlers — use `listen` groups; inline service restarts — use handlers.

---

## Pattern 6: Distro-Switching (ansible-core 2.20+)
**Purpose:** Handle multiple Linux distributions in one role.

**Alignment:** ist-gray-iac-ansible T11
**BLOCKER:** injected fact variables are deprecated. In ansible-core 2.20 `INJECT_FACTS_AS_VARS` is deprecated; in 2.24 it defaults to `False` and injected access stops working. Always use the `ansible_facts` dictionary:

```yaml
# DEPRECATED (breaks in ansible-core 2.24): ansible_distribution, ansible_os_family, ansible_pkg_mgr
# CURRENT: ansible_facts['distribution'], ansible_facts['os_family'], ansible_facts['pkg_mgr']
```

**Dialect A — include_vars (variable differences):**
```yaml
- name: Load distribution-specific variables
  include_vars: "vars/{{ ansible_facts['distribution'] }}.yml"
```
**Dialect B — when guards (task differences, ≤2 branches):**
```yaml
- name: Install Fedora-specific packages
  ansible.builtin.dnf: { name: fedora-specific-package, state: present }
  when: ansible_facts['distribution'] == 'Fedora'
```
**Dialect C — combined.**

**Best practices:** more than 2 `when: ansible_facts['distribution'] ==` blocks in one file → switch to `include_vars`; test with ansible-core 2.20+.
**Anti-pattern:** injected fact variables.

---

## Pattern 7: Pre-flight Check
**Purpose:** Detect hardware or environment capabilities before roles execute.

**Alignment:** ist-gray-iac-ansible PB3, T9

```yaml
pre_tasks:
  - name: Hardware and pre-flight capability inspection
    tags: ['always']
    block:
      - name: Check for NVIDIA PCI hardware
        ansible.builtin.command:
          argv: [sh, -c, "lspci | grep -i nvidia"]
        register: nvidia_hardware_check
        changed_when: false
        failed_when: false
        check_mode: false
      - name: Assert NVIDIA hardware present
        ansible.builtin.assert:
          that: nvidia_hardware_check.rc == 0
          fail_msg: "NVIDIA hardware not detected on {{ inventory_hostname }}"
          quiet: true
    when: role_require_nvidia | default(false) | bool
```

**Key attributes:** `check_mode: false` (runs even in check mode); `tags: ['always']`; `changed_when: false`; `failed_when: false` (use `assert` for validation).
**Anti-pattern:** running pre-flight checks in only some playbooks that need them.

---

## Verification Checklist (audit aid)

- [ ] Roles composed logically; one responsibility per role (Pattern 1)
- [ ] All tasks carry appropriate tags (Pattern 2)
- [ ] Complex tasks use block/rescue/always (Pattern 3)
- [ ] Feature flags use one dialect per role (Pattern 4)
- [ ] Service restarts use handlers with `listen` groups (Pattern 5)
- [ ] Distro-switching uses `ansible_facts` (Pattern 6)
- [ ] Pre-flight checks validate the environment (Pattern 7)
- [ ] FQCN modules; quoted file modes; no `state: latest`; no bare `include:`; no `sudo:`; ansible-lint clean; Molecule where configured

## Common Pitfalls

1. Empty `defaults/main.yml` — move user-facing config there so users can override without forking
2. Mixed feature-flag dialects — pick one per role; standard: `var | default(false) | bool`
3. Dead handlers — remove them or add the missing `notify`
4. Injected fact variables — audit and fix before ansible-core 2.24
5. Copy-pasted `environment:` blocks — extract to `group_vars` or role defaults
6. Business logic in playbook `pre_tasks`/`post_tasks` — move to roles
7. Non-idempotent roles — fix; they defeat check mode and cause spurious handler notifications
8. Per-host variable sprawl — prefer group variables; avoid `hash_behavior: merge`
