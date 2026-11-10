# Discovery Gate — Narrative Workflow

The pipeline's first gate is a **human decision**, and it is the one gate the orchestrator cannot reproduce evidence for mechanically: "reflects the repository" is a judgment the user makes over the Scout's inventory. This document is the narrative procedure for running it.

## When This Gate Runs

- This is the first piece of work in a project, or the project skill is missing.
- Any phase reports conventions that contradict the repository (stale project facts).
- The user asks for a project inventory.

## The Narrative

1. **Check for the project skill.** The Scout authors a project-conventions skill into the target project (`.vibe/skills/<project>/SKILL.md` by default — root-agnostic on other runtimes, follow the task instruction's path when it names one).
2. **If the project skill exists**, load it before planning any work. It holds the project's roles, playbooks, inventory layout, variable-scoping rules, distro targets, verification commands, and layer boundaries.
3. **If it does not exist**, delegate to **ansible-scout** before any other phase. All later phases load that skill for project facts.
4. **Re-discovery on drift.** The Scout is independently delegatable — re-run it whenever the project's structure or conventions have drifted and the skill is stale. Any phase's contradictory report routes back here.

## What the Scout Reports Back

1. Skill path written/refreshed
2. One-paragraph project summary
3. Notable conventions discovered (scoping, tags, assert discipline)
4. Gaps or inconsistencies (missing assert files, mixed dialects)
5. Recommendation for which phase the pending work should enter
6. Graph usage summary — project, index status/generation, coverage result, and which areas fell back to source verification

## Passing the Gate

The gate passes when:

- [ ] The project skill exists at the agreed path with valid frontmatter
- [ ] The orchestrator has read it and summarized the conventions to the user
- [ ] The user has reviewed the inventory before Phase 1 work begins

The gate fails or loops when the inventory contradicts the repository, when graph-derived facts were not source-verified where coverage was unknown, or when the user disagrees with a recorded convention — in every case, another Scout pass with specific feedback.

## Why a Gate Here

Everything downstream inherits from the project skill. A stale or invented convention propagates through design, implementation, refactoring, hardening, verification, and audit — each phase would then be confidently wrong. Discovery is cheap; unwinding a wrong-first-project-skill is not.
