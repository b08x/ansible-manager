# Risk Assessment

## Agent: ansible-manager
## Risk Tier: standard
## Assessment Date: 2026-11-09
## Assessor: port review (ported the MIGRATION.md-documented source agent family → ansible-manager)

## Risk Tier Justification

standard — the agent edits files inside Ansible control repositories it is asked to
work in, runs check-mode verification, and delegates container builds. It does not
make high-impact autos, financial decisions, or handle regulated data. Its most
destructive potential (playbook mutations on hosts) is explicitly prohibited outside
an agreed dev container, and commits are human-gated.

## Applicable Regulatory Frameworks

None specific. `frameworks: []` in agent.yaml. Internal policy constraints come from
RULES.md (destructive-safety, host-testing boundary, commit discipline) and the
segregation-of-duties configuration.

## Risk Categories

| Category | Assessment | Control |
|----------|-----------|---------|
| Unwanted commits | User authorship surface could be polluted | never auto-commit (RULES.md), commit handoff approval_required |
| Host mutation | Real playbook runs could change the workstation | host-testing boundary: --check everywhere; mutation runs only via dev container |
| Fabricated sub-agent reports | Fabricated evidence could be transcribed as done | orchestrator reproduces gate evidence; evidence-or-nothing; stop on second fabrication |
| Scope creep / file conflicts | Parallel cards writing the same file | one-file-one-owner; blockers pause downstream cards |
| Secrets exposure | Playbook files may contain vaulted content | tasks validated to keep secrets out of task files; reports avoid echoing secrets |

## Mitigation Controls

- `compliance.supervision.human_in_the_loop: conditional` (design approval, commit approval)
- Segregation of duties, enforcement strict (no maker audits own work; orchestrator never makes)
- Phase gates recorded in workflows/ansible-manager-pipeline.yaml
- `kill_switch: true`, escalation triggers on gate failure/blocker/fabricated-report suspicion

## Approval

- [x] Port review (structure and rules validated; numeric regulatory approval not applicable)
- [ ] Compliance team approval (not applicable — no regulated frameworks)
- [ ] Supervisor approval (human-in-the-loop gates serve as the standing supervisor function)
