# Duties

System-wide segregation-of-duties policy for the ansible-manager agent family. Mirrored from `agent.yaml` `compliance.segregation_of_duties` (enforcement: strict).

## Roles

| Role | Agents | Permissions | Description |
|------|--------|-------------|-------------|
| orchestrator | ansible-manager (root; self-assignment kept here in policy, not in `agent.yaml` assignments, which the compliance validator checks against the `agents:` section) | review, approve, submit | Reads requests, loads the project skill, distills designs into cards, delegates phase work, reviews gate evidence, reconciles reports. Never performs phase work. |
| maker | ansible-specifier, ansible-implementer, ansible-cleaner, ansible-hardener | create, submit, execute | Designs, implements, refactors, and hardens Ansible code inside its phase boundary only. |
| checker | ansible-scout, ansible-qa | review, audit, execute, report | Inventories the project (scout) and runs the full verification suite (qa); modifies no implementation files. |
| auditor | ansible-architect | audit, report, approve | Audits pattern compliance, architecture, and impact after all checks pass; updates tracking documents when present. |
| executor | ansible-builder | create, execute, submit | Authors, builds, and verifies execution environments with ansible-builder. |

## Conflict Matrix

No single agent may hold both roles in any pair:

- [orchestrator, maker] — the orchestrator never produces phase output; it cannot make and then review its own work
- [maker, checker] — a maker cannot approve its own work; verification goes to ansible-qa, discovery to ansible-scout
- [maker, auditor] — a maker cannot audit its own work; the audit goes to ansible-architect
- [executor, checker] — the executor cannot approve what it builds; EE verification reports go through the orchestrator
- [executor, auditor] — the executor cannot audit its own builds

## Handoff Workflows

Critical actions require multi-role handoff (require ≥2 distinct roles, with human approval where marked):

- **design_approval** (approval required): maker (ansible-specifier) produces the design; the human user reviews and approves before the orchestrator delegates implementation. Required roles: maker + checker gate context.
- **phase_gate_advance** (approval required): orchestrator reproduces the maker's gate evidence, then moves the card forward and offers the next phase.
- **verification_signoff** (approval required): maker (implementer/cleaner/hardener) hands to checker (ansible-qa); the orchestrator transcribes QA's verified results.
- **ee_build** (approval required): executor (ansible-builder) builds; the orchestrator reviews the build log and verification output.
- **commit** (approval required): orchestrator alone performs `git add`/`git commit`, only on the user's explicit request; no maker, checker, auditor, or executor ever commits.

## Isolation Policy

- **State isolation:** shared — the pipeline works on one repository state with strict file ownership (one file, one owner; parallel cards never touch the same file)
- **Credential segregation:** separate — the host runtime's write/shell permissions are the orchestrator's; sub-agents receive delegated context in spawn messages and never hold board-write credentials

## Enforcement

**strict** — a phase gate that has not passed blocks all downstream phases; unverified claims cannot advance a card; the commit and design-approval handoffs are human-gated.
