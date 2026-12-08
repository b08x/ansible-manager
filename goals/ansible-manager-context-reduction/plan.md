# Execution Plan: Ansible Manager Context Reduction

**Status:** Approved by the user in chat on 2026-12-08. Plannotator review was unavailable because the sandbox denied local socket creation.

## Solution Approach

Reduce the Ansible Manager stack’s default prompt and coordination overhead while preserving its strict maker/checker/auditor/executor boundaries. Keep the eight specialists, including separate Cleaner and Hardener agents; make workflow phases conditional, load detailed Ansible references only for relevant work, and enforce the existing human approval gates. Reconcile the current uncommitted 7-pattern and model-routing edits as input to the work: preserve them, but keep the detailed pattern catalog out of default prompts.

## Ordered Steps

### 1. Capture the baseline and protect the existing work

**Touches:** `agent.yaml`, `agents/*/agent.yaml`, `skills/ansible-patterns-anti-patterns/`, `README.md`, current Git working tree; goal artifacts under `goals/ansible-manager-context-reduction/`.

- Record `git status` and the current diff; treat existing modifications as user work and do not reset, overwrite, or stage them.
- Capture exported system-prompt word and byte counts for each supported runtime, plus a per-agent skill/context inventory. Record exact export commands and counts in a baseline note.
- Record current validators and their behavior before changing agent or workflow structure.

**Verification:** Baseline output is reproducible from the recorded commands; `git diff` still contains all pre-existing edits.

### 2. Make skill loading task-specific and keep skill entry points short

**Touches:** root `agent.yaml`; `agents/*/agent.yaml`; `config/default.yaml`, `config/mistral-vibe.yaml`, `config/antigravity-cli.yaml`; `skills/ansible-patterns-anti-patterns/SKILL.md` and its references; related skill documentation.

- Confirm how OpenGAP and both target runtimes load root and sub-agent `skills` before changing assignments. Use only supported mechanisms; do not assume lazy loading if the format eagerly embeds skills.
- Keep the root’s default context to orchestration and concise project-policy material. Make `git-commit` available only for an explicitly requested commit; make SIFT Graph available for graph-backed discovery/audits; keep Builder guidance with the on-demand builder task.
- Give Ansible authoring, cleanup, hardening, QA, and audit only the concise pattern/practice context they need. Keep detailed examples and rationale in reference files that a phase loads when applicable.
- Reshape the in-progress 7-pattern `SKILL.md` into a short index. Put the full 7-pattern catalog, worked examples, and migration detail in on-demand references. Preserve the user’s intended 7-pattern simplification while avoiding an always-loaded 580-line skill body.
- Preserve the distinct roles and model routing already added to the manifests; ensure runtime variants retain equivalent model/tool behavior.

**Verification:** Export each supported runtime and compare root and agent word/byte counts with Step 1. Confirm unrelated tasks no longer include Git, SIFT, Builder, or full pattern detail; relevant phases can still retrieve their references. Confirm every skill path resolves in each export.

### 3. Remove repeated policy text without weakening role boundaries

**Touches:** root `RULES.md`, `DUTIES.md`, `PROMPT.md`, `SOUL.md`, `AGENTS.md`; `agents/*/{RULES,DUTIES,SOUL}.md`; `agent.yaml` compliance data.

- Keep the machine-checked segregation-of-duties assignments and conflict matrix canonical in the compliance manifest, with the root `DUTIES.md` as the readable policy view.
- Remove repeated root “Hard Rules” restatements and trim common task-card/evidence language duplicated across specialist rules. Retain short, actionable role-specific permissions, prohibitions, file ownership, and handoffs in each specialist.
- Align the manager’s default task framing with the actual phase-aware workflow and preserve the explicit no-auto-commit and safe-execution rules.

**Verification:** Compare root and specialist policies against `agent.yaml` assignments; confirm every agent retains its allowed/prohibited work and handoff; search for conflicting duplicates and contradictory commit/safety instructions.

### 4. Route requests through only the necessary phases

**Touches:** `workflows/ansible-manager-pipeline.yaml`, `PROMPT.md`, `SOUL.md`, `AGENTS.md`, `README.md`, and `scripts/check_port.py` if its workflow checks need to cover the new routing contract.

- Define the supported entry phases and their required downstream paths, including how an explicit user phase or manager classification selects a route.
- Run Scout only when the project skill is missing or stale. Keep design approval before implementation. Route implementation, cleanup, hardening, verification, and audit according to the request and required gates; keep Cleaner and Hardener distinct but conditional. Keep Builder as an on-demand cross-cutting route and retain a full-pipeline path.
- Ensure downstream dependencies and conditions permit each valid route without starting skipped phases. Do not create kanban cards for phases that are not on the selected path.
- Reconcile “six-phase”/“Phase 0–6” labels and remove active “15 patterns” references in favor of the selected seven-pattern catalog. Keep historical migration notes clearly labeled as historical.

**Verification:** Validate the workflow DAG and all referenced steps/outputs. Exercise representative routes (discovery, design, implementation, cleanup, hardening, verification, audit, full pipeline, and Builder) against the routing contract. Confirm a focused request does not invoke unrelated agents.

### 5. Make discovery and design approvals real blocking gates

**Touches:** `workflows/ansible-manager-pipeline.yaml`, `scripts/check_port.py`, and runtime/export instructions only if the supported workflow semantics require them.

- Make the downstream route test the explicit approval result, not merely the existence of a non-missing artifact.
- Define behavior for `false`, missing, stale, or malformed approval outputs: stop before dependent work and return the reason to the user.
- Verify that the workflow format and both target runtimes actually enforce the conditions. If conditions are descriptive only, encode the blocking check in the executable host instructions and do not claim the gate is enforced by YAML alone.

**Verification:** Test that false/missing discovery approval blocks design and that false/missing design approval blocks implementation/card creation; test the approved path advances. Have the port checker reject gate conditions that only test artifact presence.

### 6. Reconcile manifests, docs, and validation tooling

**Touches:** `agent.yaml`, all `agents/*/agent.yaml`, `README.md`, `MIGRATION.md`, `CHANGELOG.md`, `skills/ansible-patterns-anti-patterns/`, and `scripts/check_port.py`.

- Synchronize all active descriptions and checklists with the 7-pattern catalog, phase-routing behavior, approval gates, and preserved agent topology.
- Keep model-routing manifests and README routing tables consistent for each agent and supported runtime.
- Update `check_port.py` expectations for the concise skill entry point, reference layout, workflow paths, and routing/approval invariants. Keep the checker aligned with supported OpenGAP schema rather than inventing fields.
- Update README layout and usage examples so users can select focused phases and still request the full pipeline.

**Verification:** Run root and per-agent OpenGAP validation, compliance validation, and the repository’s port-integrity checker. Export each supported runtime and inspect representative root and sub-agent prompts for skill leakage, contradictory instructions, valid tool mappings, and intact SoD boundaries.

### 7. Compare the result and close the change

**Touches:** `goals/ansible-manager-context-reduction/` and the implementation files above.

- Compare final exported prompt sizes and agent counts with the Step 1 baseline; record the reduction and any required contexts that remain.
- Review `git diff` to confirm all pre-existing changes remain and only in-scope changes were added. Do not commit unless explicitly requested.

**Verification:** All accepted facts are met; prompt-size results show a reduction; schema, compliance, route, gate, and port-integrity checks pass for supported runtimes.

## Risks and Open Questions

- OpenGAP or a target runtime may not support conditional workflow execution the way the current YAML implies. Confirm the actual semantics before choosing syntax; preserve gates in the runtime prompt if needed.
- Sub-agent manifests may resolve skills relative to each agent directory rather than inherit root skills. Confirm export behavior before relocating skill assignments.
- The current working tree contains user changes, including a 7-pattern rewrite and model metadata. Treat them as protected input and reconcile by diff; do not reset or overwrite them.
- Context savings depend on the runtime’s prompt assembly. Measure exported prompts for each supported runtime rather than using source line count as the result.
- Existing validator assumptions may encode the old skill layout or phase count. Update those checks alongside the manifests and workflow.
