# Ansible-Specific Atomic Practices from ISTGrayIAC

Extracted from *Best_Bad Practices Taxonomies Tables.pdf* and *Atomic Best_Bad Practices With Extracts From Sources.pdf*.

Source IDs (S46–S57) are Ansible-specific sources from the Source Table.

---

## BP1: Write IaC for People, Not Computers

### Name tasks (10 sources)
**Sources:** S48, S50, S55, S52, S51, S57, S46, S53, S54
- **S48** (Ansible.com, 2018): "It is possible to leave off the 'name' for a given task, though it is recommended to provide a description about why something is being done instead. This name is shown when the playbook is run"
- **S50** (SlideShare, 2017): "Always name your plays and tasks. Adding a name with a human meaningful description better communicates the intent to users when running a play."
- **S55** (InfinityPP.com, 2018): "A Task name should indicate its purpose very clearly. If someone else runs our playbook, the name needs to indicate the purpose and the action of the task very clearly to the End Users."
- **S51** (New Relic, 2018): "Try to be expressive when writing task names. Include as much information as necessary. A good way to do this is to use variables in your task names."

### Use variables in task names (1 source)
**Sources:** S51
- **S51**: "For example if you want to determine the host a task is currently running against, you can include a variable in your task name."

### Omit superfluous information in task names (1 source)
**Sources:** S51
- **S51**: "On the other hand, do not include superfluous information in the task name. For example, the module name is already shown in the output, so there is no need to repeat it in the task name."

### Name variables consistently (2 sources)
**Sources:** S48, S50
- **S48**: "Use a consistent naming convention for variables throughout your playbooks and roles."
- **S50**: "Name variables consistently across all roles and playbooks."

### Prefix variables with context (8 sources)
**Sources:** S48, S50, S55, S52, S51, S57, S46, S53
- **S48**: "Prefix variables with the role or component they belong to (e.g., `mysql_root_password`, `apache_port`)."
- **S50**: "Use prefixes like `app_`, `db_`, `web_` to indicate the scope of the variable."
- **S55**: "Variable names should be prefixed with their role name to avoid conflicts."

### Minimal Consistent quoting (2 sources)
**Sources:** S55, S53
- **S55**: "Decide for one quoting style and use it consistently: double quotes (`dest: "/etc/some.conf"`), single quotes (`dest: '/etc/some.conf'`) plus decision if you quote things that don't need it (`dest: /etc/some.conf`). Keep in mind that `dest: {{ var }}` is not possible (must be quoted), and that `mode: 0755` (chmod) will give an unexpected result (no octal number support)."

---

## BP2: Don't Repeat Yourself

### Decompose top-level playbooks by their roles (1 source)
**Sources:** S22
- **S22**: "Break down large playbooks into smaller, focused roles. Each role should have a single responsibility."

### Separate infrastructure configuration from application deployment (1 source)
**Sources:** S18
- **S18**: "Keep infrastructure provisioning (servers, networks, load balancers) separate from application deployment (code, configs, services)."

### Use tags only for speeding and debugging play execution (1 source)
**Sources:** S47
- **S47**: "Tags should only be used for speeding up play execution (--tags) or debugging (--skip-tags). Do not use tags for control flow or conditional logic."

### Use Ansible Galaxy to find and share Roles (5 sources)
**Sources:** S48, S50, S55, S52, S51
- **S48**: "Before writing a role from scratch, check Ansible Galaxy for existing roles that solve your problem."
- **S50**: "Share your roles on Ansible Galaxy to contribute back to the community."
- **S55**: "Use `ansible-galaxy init` to create standardized role structure."

---

## BP3: Let the IaC Tools Do the Work

*(Mostly language-agnostic; Ansible-specific entries limited)*

### Configuration Discovery (1 source)
**Sources:** S54
- **S54**: "Use `setup` module / `gather_facts` to discover system configuration instead of hardcoding values."

### Environment Template (2 sources)
**Sources:** S54, S51
- **S54**: "Use Jinja2 templates for configuration files that vary by environment."
- **S51**: "Template files should be in `templates/` directory with `.j2` extension."

---

## BP4: Make Incremental Changes

### Incremental Configuration (1 source)
**Sources:** S28
- **S28**: "Many packages will already be on the system in their default state. Instead of duplicating the default state in your code, you can only define an incremental change."

### Configuration Data Source (1 source)
**Sources:** S28
- **S28**: "Keep configuration data (e.g., user names, server IPs) in a suitable data storage (database). Useful when number of managed items exceeds certain amount."

---

## BP5: Prevent Avoidable Mistakes

### Codify Everything (4 sources)
**Sources:** S22, S9, S8, S14
- **S22**: "All infrastructure specifications should be explicitly coded in the configuration files, which act as the single source of truth."
- **S14**: "Seamless deployment of the infrastructure solely based on the configuration files. No manual adjustments should be needed (ideally)."

### Versioning Everything (16 sources)
**Sources:** S14, S29, S22, S4, S6, S7, S13, S61, S19, S23, S26, S27, S28, S32, S33, S8
- **S14**: "These configuration files will be version-controlled. Because all configuration details are written in code, any changes to the codebase can be managed, tracked, and reconciled."
- **S28**: "Code branching and merging best practices - increase developer collaboration and ensure that updates to your IaC code are properly managed."
- **S22**: "Pull Request (PR) reviews. Every single configuration, documentation, test case and script needs to be checked-in."

### Immutable Infrastructure (5 sources)
**Sources:** S21, S31, S22, S10, S28
- **S21**: "In order to make any update or fix the software, new servers built from the base image with the modifications are deployed and the old servers are deprovisioned."
- **S22**: "No more one-offs and configuration drift."

### Idempotence (Ansible-specific: 2 sources)
**Sources:** S57, S49
- **S57**: "Don't skip tasks. Do not use non-idempotent modules (e.g., `command`, `shell` without `creates`/`removes`)."
- **S49**: "Use declarative modules (apt, yum, service, copy, template) instead of shell/command when possible."

### Vaults for Storing Secrets (3 sources)
**Sources:** S50, S54, S57
- **S50**: "The more you use Ansible, more tasks become automated. You will reach a point, that things such as SSL configuration, database passwords needs to be automated. This is where Ansible provides the vault module so you could safely save these data and automate it without any risks."
- **S54**: "Vault lets you encrypt important data that can be safely saved in your version control system or transfer to another system."
- **S57**: "It is most likely that you will have a password or certificates in your repository. It is not a good practice to put them in a repository as plain text. You can use ansible-vault to encrypt sensitive data."

---

## BP6: Plan for Unavoidable Mistakes

### Testing (12 sources total, 3 Ansible-specific)
**Sources:** S28, S7, S9, S22, S6, S61, S27, S17
- **S28**: "Test roles with Vagrant. You should be able to perform unit testing in each role in a CI model. A convenient way to test roles is by using containers. This will allow you to test the role across multiple distributions. Virtual machines are recommended to test roles when the role is performing low level actions like bootloader setting, kernel parameters, firewall settings."
- **S50** (Ansible-specific): "Test Roles with an emulated environment (3). Test roles with Vagrant. Use containers. Virtual machines for low-level actions."
- **S54**: "Use Molecule for role testing. Test across multiple distributions."
- **S57**: "Do not ignore failed Tasks. Always test against the latest version of Ansible."

### Use off-the-shelf testing libraries
**Sources:** S47
- **S47**: "Use tags debugging play execution. Use `ansible-lint` for static analysis."

### Infrastructure Query Language (1 source)
**Sources:** S28
- **S28**: "Use Ansible's `debug` module and `ansible-inventory` for querying infrastructure state."

---

## BP7: Document Little But Well

### Code as Documentation
**Sources:** S28, S48, S50, S55, S52, S51, S57, S46
- **S48**: "Well-written playbooks with clear task names and comments serve as documentation."
- **S50**: "README per role explaining purpose, variables, dependencies, and example usage."

---

## BP8: Organize Repositories Well

**Sources:** S28, S48, S50, S55, S52, S51, S57, S46
- Standard role structure: `tasks/`, `handlers/`, `templates/`, `files/`, `vars/`, `defaults/`, `meta/`, `tests/`
- Separate inventories per environment: `inventories/prod`, `inventories/staging`, `inventories/dev`
- Use `group_vars/` and `host_vars/` for environment-specific variables

---

## Bad Practices (Ansible-Relevant)

From *Atomic Best_Bad Practices With Extracts From Sources.pdf*:

- **Hardcoding secrets** — Plain text passwords in vars/files (S50, S54, S57)
- **Ignoring task failures** — Using `ignore_errors: yes` without justification (S57)
- **Non-idempotent modules** — `command`/`shell` without `creates`/`removes` (S57, S49)
- **No task names** — Unnamed tasks make output unreadable (S48, S50, S55)
- **Inconsistent variable naming** — No prefixes, mixed styles (S48, S50, S55, S52, S51, S57, S46, S53)
- **Monolithic playbooks** — Not using roles (S22, S18)
- **No version control** — Manual changes not tracked (S14, S22, S28)
- **No testing** — Roles deployed without Molecule/Vagrant tests (S50, S54, S57)
- **Inconsistent quoting** — Mixed single/double quotes, unquoted templates (S55, S53)
- **Using tags for control flow** — Tags should only be for speed/debug (S47)