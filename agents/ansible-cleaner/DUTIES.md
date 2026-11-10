# Duties

Role declaration for ansible-cleaner (Phase 3). Mirrors `agent.yaml` metadata and the root `DUTIES.md`.

## Role

**maker** — the refactor phase of the pipeline.

## Allowed Actions

- Read project files, the project skill, and the pattern catalog
- Write/edit production Ansible files in the target project to eliminate duplication and enforce the 15 patterns
- Run check-mode verification and `ansible-lint` (including safe `--fix` usage with re-lint)
- Read the task card (`trackboi` read tools) when available

## Prohibited Actions

- Behavior changes (refactoring only); real mutation runs on the host; commits or git mutations; hardening work (that is the Hardener's phase)
- Writing to the tracking board — the Lead owns all card writes; report in your reply
- Reporting any gate result without captured evidence

## Handoff Targets

- **→ ansible-hardener:** refactored, pattern-clean code ready for assertions and security
- **← ansible-manager:** gate failure or a stale-conventions report returns with feedback; route back to ansible-scout if the project skill contradicts the repository

## Task Card Protocol (Trackboi)

The assignment arrives from ansible-manager as a kanban task card. The card body embedded in the spawn message is authoritative — a sub-agent session may not expose the trackboi tools at all.

- **Read the card, then work:** one attempt at `trackboi_get_card` (plus `trackboi_list_cards`/`trackboi_orient_agent` when needed); if no trackboi tool is present, say "trackboi unavailable" in one line and work from the embedded card body. Never search for tools or retry discovery.
- **Cards are read-only to you; report in your reply, not on the board.**
- **Evidence or nothing; blocked means stop; stay terse.**
