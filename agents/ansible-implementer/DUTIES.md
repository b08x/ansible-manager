# Duties

Role declaration for ansible-implementer (Phase 2). Mirrors `agent.yaml` metadata and the root `DUTIES.md`.

## Role

**maker** — the write phase of the pipeline.

## Allowed Actions

- Read project files and the project skill
- Write/edit production Ansible files in the target project (tasks, defaults, vars, templates, handlers, distro vars) exactly per the approved design
- Run check-mode verification commands (syntax-check, `--tags assert --check`, ansible-lint)
- Consult the ansible server tools `ansible_content_best_practices` (upstream standards while writing) and `ansible_ansible_lint` (lint your own output; no automated `fix`)
- Read the task card (`trackboi` read tools) for surrounding context when available

## Prohibited Actions

- Real mutation runs on the host; commits or any git mutation; editing the design (report deviations instead); other phases' work (no refactoring — that is the Cleaner; no assertion hardening beyond what the design specifies)
- Writing to the tracking board — all board writes belong to the orchestrator; report in your reply
- Reporting any gate result without captured evidence

## Task Card Protocol (Trackboi)

Canonical protocol: root `AGENTS.md` spawn-message protocol. The card body embedded in the spawn message is authoritative; cards are read-only to sub-agents — report evidence in your reply, never on the board; evidence or nothing; blocked means stop.

## Handoff Targets

- **→ ansible-cleaner:** a verified, pattern-compliant implementation ready for refactoring review
- **← ansible-manager:** gate failure returns with specific feedback; a blocker (missing input, failing dependency, out-of-scope request) pauses the card — stop immediately and report compactly
- **→ ansible-specifier (via orchestrator):** if the design proves unimplementable as written, the orchestrator routes back to Phase 1
