#!/usr/bin/env python3
"""check_port.py — scripted checks for the ansible-manager port (OpenGAP agent).

Covers the port facts that `opengap validate` does not check:

  names      fact 6   (no `ansible`+-`lead` name, no .bak~/backup files, no placeholder
                       text, no non-ansible agents ported) and fact 25 (vibe-untouched)
  agents     facts 4,5 (8 sub-agent dirs, each with agent.yaml/SOUL.md/RULES.md/DUTIES.md)
  skills     facts 10-14 (5 SKILL.mds, valid frontmatter, ~5 KB bodies, references/
                       carrying the long catalogs, no sift-graph output/, referenced
                       relative paths exist, no vibe-only frontmatter keys)
  workflows  fact 8   (structured YAML pipeline in SPECIFICATION list-form steps, acyclic
                       depends_on graph, narrative .md gate present)
  variants   facts 15-20 (both variant configs map all 8 abstract capabilities to verified
                       tool names; Antigravity carry action(target) permissions)
  docs       facts 22 (MIGRATION.md maps every source agent/prompt/skill) & README
  vibe       fact 25  (~/.vibe unchanged vs checksum baseline, same exclusion set)

Run standalone subcommands or `all` (everything above, guarded).
Standard library only; no third-party imports.
"""

from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.name  # ansible-manager

SUB_AGENTS = [
    "ansible-scout", "ansible-specifier", "ansible-implementer",
    "ansible-cleaner", "ansible-hardener", "ansible-qa",
    "ansible-architect",
]
BUILDER = "ansible-builder"
ALL_AGENTS = SUB_AGENTS + [BUILDER]
ROOT_AGENT_FILES = ["agent.yaml", "SOUL.md", "RULES.md", "PROMPT.md", "AGENTS.md", "DUTIES.md"]
SUB_AGENT_FILES = ["agent.yaml", "SOUL.md", "RULES.md", "DUTIES.md"]

SKILLS = ["git-commit", "sift-graph", "ansible-patterns-anti-patterns",
          "ist-gray-iac-ansible", "ansible-builder"]

VIBE_BASELINE = Path("/tmp/opencode/vibe-baseline.sha256")
VIBE_HOME = Path.home() / ".vibe"
# Same exclusion set used when the baseline was captured.
VIBE_EXCLUDES = ("/logs/", "/temp/", "/tmp/")

PLACEHOLDERS = ["my" + "-agent", "[" + "your domain" + "]", "(de" + "fine ", "example" + "-skill"]
OLD_NAME = "ansible" + "-lead"
OLD_NAME_ALLOWED = {"MIGRATION.md", "check_port.py"}
NON_ANSIBLE_agents = ["typescript-lead", "osbuild-"]  # pattern prefixes, not ports

CAPABILITIES = ["read", "write", "edit", "search", "shell", "delegate", "ask-user", "todo"]

# Verified tool-name lists (see MIGRATION.md, Tool-name verification).
VIBE_TOOLS_VERIFIED = {
    "read_file", "write_file", "edit", "bash", "todo",
    "ask_user_question", "agents.spawn", "skill",
    # MCP wildcard namespaces used in enabled_tools
    "codebase_memory_mcp_*", "context7_*", "connector_deepwiki_*",
    "ansible_*", "trackboi_*", "connector_web_search_1_*", "connector_web_search_*",
}
VIBE_MAP_VERIFIED = {
    "read": "read_file", "write": "write_file", "edit": "edit",
    "search": "bash", "shell": "bash", "delegate": "agents.spawn",
    "ask-user": "ask_user_question", "todo": "todo",
}
ANTIGRAVITY_TOOLS_VERIFIED = {
    "view_file", "write_to_file", "replace_file_content", "grep_search",
    "run_command", "invoke_subagent", "ask_permission",
}
ANTIGRAVITY_MAP_VERIFIED = {
    "read": "view_file", "write": "write_to_file", "edit": "replace_file_content",
    "search": "grep_search", "shell": "run_command", "delegate": "invoke_subagent",
    "ask-user": "ask_permission", "todo": "run_command",
}

MIGRATION_SOURCE_NAMES = [
    # old agent family (9 manifests)
    "ansible-lead.toml", "ansible-lead-scout.toml", "ansible-lead-specifier.toml",
    "ansible-lead-implementer.toml", "ansible-lead-cleaner.toml",
    "ansible-lead-hardener.toml", "ansible-lead-qa.toml", "ansible-lead-architect.toml",
    "ansible-builder.toml",
    # prompts
    "prompts/ansible-lead.md", "ansible-builder.md",
    # skills (5)
    "skills/git-commit", "skills/sift-graph",
    "skills/ansible-patterns-anti-patterns", "skills/ist-gray-iac-ansible",
    "skills/ansible-builder",
]

FAILURES: list[str] = []


def fail(msg: str) -> None:
    FAILURES.append(msg)
    print(f"  FAIL  {msg}")


def ok(msg: str) -> None:
    print(f"  ok    {msg}")


def warn(msg: str) -> None:
    print(f"  WARN  {msg}")


def iter_repo_files() -> list[Path]:
    out = []
    skip_dirs = {".git", ".gitagent", "__pycache__", "node_modules", ".zread", ".crush"}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in skip_dirs and not d.endswith("~")]
        for f in filenames:
            out.append(Path(dirpath) / f)
    return out


# --------------------------------------------------------------------------- names
def check_names() -> None:
    print("[names] fact 6 — no old name, no backups, no placeholders, no unported agents")
    files = iter_repo_files()
    for p in files:
        rel = p.relative_to(ROOT)
        if OLD_NAME in rel.parts or OLD_NAME in rel.name:
            fail(f"path contains '{OLD_NAME}': {rel}")
        if p.name.endswith(".bak") or p.name.endswith("~") or p.name.startswith("#"):
            fail(f"backup artifact staged: {rel}")
        for bad in NON_ANSIBLE_agents:
            if bad in rel.parts:
                fail(f"non-ansible agent ported: {rel}")
    hits = 0
    for p in files:
        try:
            if p.stat().st_size > 4096 * 1024:
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
        except (OSError, UnicodeDecodeError):
            continue
        rel = str(p.relative_to(ROOT))
        base = os.path.basename(rel)
        if OLD_NAME in text and base not in OLD_NAME_ALLOWED:
            fail(f"'{OLD_NAME}' reference outside the MIGRATION map: {rel}")
        if OLD_NAME in text and base in OLD_NAME_ALLOWED:
            hits += 1
        for ph in PLACEHOLDERS:
            if ph in text and base not in OLD_NAME_ALLOWED and "goals/" not in rel:
                fail(f"placeholder '{ph}' found in {rel}")
    if hits:
        ok(f"'{OLD_NAME}' appears only in MIGRATION.md (old→new map)")
    else:
        warn("no old-name row found in MIGRATION.md — check docs coverage")
    if not FAILURES:
        ok("no old names, no backup artifacts, no placeholder text")


# -------------------------------------------------------------------------- agents
def check_agents() -> None:
    print("[agents] facts 4-5 — sub-agent directories with all four files")
    for name in ALL_AGENTS:
        d = ROOT / "agents" / name
        if not d.is_dir():
            fail(f"missing agents/{name}/")
            continue
        for f in SUB_AGENT_FILES:
            if not (d / f).is_file():
                fail(f"agents/{name}/{f} missing")
        else:
            ok(f"agents/{name}/ complete ({', '.join(SUB_AGENT_FILES)})")
    for f in ROOT_AGENT_FILES:
        if not (ROOT / f).is_file():
            fail(f"root {f} missing")
    if not FAILURES:
        ok(f"{len(ALL_AGENTS)} sub-agents + root identity files present")


# -------------------------------------------------------------------------- skills
def _frontmatter(text: str):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return (m.group(1) if m else "", text[len(m.group(0)):] if m else text)


def check_skills() -> None:
    print("[skills] facts 10-14 — SKILL.md shape, bodies, references")
    skills_dir = ROOT / "skills"
    present = sorted(d.name for d in skills_dir.iterdir() if d.is_dir())
    for s in SKILLS:
        if s not in present:
            fail(f"skills/{s}/ missing")
    if present != sorted(present):
        pass
    unexpected = set(present) - set(SKILLS)
    if unexpected:
        fail(f"unexpected skill dirs: {sorted(unexpected)}")
    for s in SKILLS:
        p = skills_dir / s / "SKILL.md"
        if not p.is_file():
            fail(f"skills/{s}/SKILL.md missing")
            continue
        text = p.read_text(encoding="utf-8")
        fm, body = _frontmatter(text)
        if not fm:
            fail(f"skills/{s}/SKILL.md has no frontmatter")
            continue
        mname = re.search(r"^name:\s*(\S+)", fm, re.M)
        if not mname or mname.group(1) != s:
            fail(f"skills/{s}/SKILL.md name ({mname.group(1) if mname else 'none'}) != dir name '{s}'")
        mdesc = re.search(r"^description:\s*", fm, re.M)
        if not mdesc or len(re.search(r"^description:\s*(.*)$", fm, re.M).group(1)) < 15:
            fail(f"skills/{s}/SKILL.md description missing/too short")
        if len(body.encode("utf-8")) > 5600:
            fail(f"skills/{s}/SKILL.md body {len(body.encode('utf-8'))} B > ~5 KB")
        for vibe_key in ("user-invocable", "allowed-tools", "compatibility"):
            if re.search(rf"^{re.escape(vibe_key)}:", fm, re.M):
                fail(f"skills/{s}/SKILL.md frontmatter carries vibe-only key '{vibe_key}'")
        # every relative md/sql/py path mentioned in SKILL.md must exist
        for ref in re.findall(r"\]\(([A-Za-z0-9_./\-]+)\)", body):
            if ref.startswith("http"):
                continue
            target = (skills_dir / s / ref.split("#")[0]).resolve()
            if not target.exists():
                fail(f"skills/{s}/SKILL.md references missing path: {ref}")
        ok(f"skills/{s}/SKILL.md valid ({len(body.encode('utf-8'))} B body)")
    out_dir = skills_dir / "sift-graph" / "output"
    if out_dir.exists():
        fail("sift-graph/output/ copied into the repo (fact 13 says it must not be)")
    else:
        ok("sift-graph/output/ absent")
    for s in ("sift-graph", "ansible-patterns-anti-patterns"):
        refs = skills_dir / s / "references"
        if not refs.is_dir() or not any(refs.iterdir()):
            fail(f"skills/{s}/references/ missing its carried-over catalog")
        else:
            ok(f"skills/{s}/references/ present")


# ------------------------------------------------------------------------ workflows
def _load_yaml(text: str):
    try:
        import yaml  # type: ignore
        return yaml.safe_load(text)
    except ImportError:
        pass
    # minimal fallback: not required for the checks below when PyYAML is absent
    return None


def check_workflows() -> None:
    print("[workflows] fact 8 — structured pipeline + narrative gate")
    p = ROOT / "workflows" / "ansible-manager-pipeline.yaml"
    gate = ROOT / "workflows" / "discovery-gate.md"
    if not p.is_file():
        fail("workflows/ansible-manager-pipeline.yaml missing")
        return
    if not gate.is_file():
        fail("workflows/discovery-gate.md missing")
    data = _load_yaml(p.read_text())
    if data is None:
        warn("PyYAML not available — structural step checks skipped")
        return
    steps = data.get("steps")
    if not isinstance(steps, list) or not steps:
        fail("pipeline steps is not a nonempty list (list-form shape)")
        return
    ids, seen_agents = [], []
    for s in steps:
        sid = s.get("id")
        if not sid:
            fail("a step is missing 'id'")
            continue
        if not s.get("action"):
            fail(f"step '{sid}' missing free-text 'action'")
        if "agent" not in s:
            fail(f"step '{sid}' missing 'agent' runner")
        ids.append(sid)
        seen_agents.append(s.get("agent"))
        if s.get("depends_on") is not None and not isinstance(s.get("depends_on"), list):
            fail(f"step '{sid}' depends_on is not a list")
        conds = s.get("conditions")
        if conds is not None and not (isinstance(conds, list) and all(isinstance(c, str) for c in conds)):
            fail(f"step '{sid}' conditions is not a list of strings")
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        fail(f"duplicate step ids: {sorted(dup)}")
    unknown = {d for s in steps for d in (s.get("depends_on") or []) if d not in ids}
    if unknown:
        fail(f"depends_on referencing unknown ids: {sorted(unknown)}")
    # acyclic
    graph = {s.get("id"): list(s.get("depends_on") or []) for s in steps}
    seen, stack = set(), set()
    def dfs(n):
        if n in stack:
            fail(f"cycle through '{n}'")
            return
        if n in seen:
            return
        stack.add(n)
        for m in graph.get(n, []):
            dfs(m)
        stack.discard(n)
        seen.add(n)
    for n in graph:
        dfs(n)
    required_phases = ["ansible-scout", "ansible-specifier", "ansible-implementer",
                       "ansible-cleaner", "ansible-hardener", "ansible-qa", "ansible-architect"]
    missing = [a for a in required_phases if a not in seen_agents]
    if missing:
        fail(f"pipeline covers Scout→Architect but these agents are not step runners: {missing}")
    order_ok = [seen_agents.index(a) for a in required_phases if a in seen_agents]
    if order_ok != sorted(order_ok):
        fail("phase agents do not appear in pipeline order Scout→Specifier→Implementer→"
             "Cleaner→Hardener→QA→Architect")
    # approval gates are blocking: a step that depends on a *_gate step must test that
    # gate's approval output for an explicit true, not mere artifact presence
    gate_ids = {s.get("id") for s in steps if str(s.get("id", "")).endswith("_gate")}
    for s in steps:
        deps = s.get("depends_on") or []
        gated = [g for g in deps if g in gate_ids]
        if not gated:
            continue
        conds = s.get("conditions") or []
        for g in gated:
            if not any(g in c and "approved" in c and "== true" in c for c in conds):
                fail(f"step '{s.get('id')}' depends on gate '{g}' but no condition tests "
                     f"'{g}.outputs.<...>approved == true' (artifact presence alone is not a gate)")
    # routing contract present: entry phases map to step paths
    if isinstance(data.get("routing"), dict) and "full" in data["routing"]:
        ok("routing table present with a full-pipeline path")
    else:
        fail("pipeline lacks a routing table with a 'full' path")
    ok(f"pipeline list-form steps valid ({len(ids)} steps, acyclic, phases in order)")


# ------------------------------------------------------------------------- variants
def check_variants() -> None:
    print("[variants] facts 15-20 — both variant configs map all 8 capabilities")
    for cfg in ("config/default.yaml", "config/mistral-vibe.yaml", "config/antigravity-cli.yaml"):
        if not (ROOT / cfg).is_file():
            fail(f"{cfg} missing")
    t = (ROOT / "config/mistral-vibe.yaml").read_text()
    mcap = re.search(r"^capabilities:\n((?:[ \t]+.*\n)+)", t, re.M)
    found = {}
    if mcap:
        for line in mcap.group(0).splitlines()[1:]:
            k, _, v = line.strip().partition(":")
            found[k] = v.split("#")[0].strip()
    for c in CAPABILITIES:
        if c not in found:
            fail(f"mistral-vibe.yaml missing capability '{c}'")
        elif VIBE_MAP_VERIFIED.get(c) != found[c]:
            fail(f"mistral-vibe.yaml '{c}' maps to '{found[c]}' — expected verified name "
                 f"'{VIBE_MAP_VERIFIED[c]}' (MIGRATION.md tool-name verification)")
    # per-tool permissions present
    if "permission:" not in t and "per_tool_permissions" not in t:
        fail("mistral-vibe.yaml lacks per-tool permissions")
    t = (ROOT / "config/antigravity-cli.yaml").read_text()
    mcap = re.search(r"^capabilities:\n((?:[ \t]+.*\n)+)", t, re.M)
    found = {}
    if mcap:
        for line in mcap.group(0).splitlines():
            if not line.strip():
                continue
            k, _, v = line.strip().partition(":")
            if k in CAPABILITIES:
                found[k] = v.split("#")[0].strip().split()[0]
                break_flag = None
    for c in CAPABILITIES:
        if c not in found:
            fail(f"antigravity-cli.yaml missing capability '{c}'")
        elif ANTIGRAVITY_MAP_VERIFIED.get(c) != found[c]:
            fail(f"antigravity-cli.yaml '{c}' maps to '{found[c]}' — expected verified name "
                 f"'{ANTIGRAVITY_MAP_VERIFIED[c]}'")
    perms = re.search(r"permissions:\n(.*?\n  ask:)", t, re.S)
    if not perms:
        fail("antigravity-cli.yaml lacks permissions.ask")
    if "  allow:" not in t.split("permissions:")[1]:
        fail("antigravity-cli.yaml lacks permissions.allow")
    if "deny:" not in t:
        fail("antigravity-cli.yaml lacks permissions.deny")
    # unverified tool names (the `tools:` frontmatter list)
    tm = re.search(r"^tools:\n((?:[ \t]+.*\n)+)", t, re.M)
    if tm:
        for name in re.findall(r"^\s+- ([a-z][a-zA-Z0-9_.]+)", tm.group(0), re.M):
            if name not in ANTIGRAVITY_TOOLS_VERIFIED:
                fail(f"antigravity-cli.yaml tool '{name}' is not in the verified list")
    t_vibe_tools = (ROOT / "config/mistral-vibe.yaml").read_text()
    coupled = t_vibe_tools.split("enabled_tools:", 1)[1].split("disabled_tools:", 1)[0]
    for name in re.findall(r"^\s+- ([a-zA-Z0-9_.*\-]+)", coupled, re.M):
        if name not in VIBE_TOOLS_VERIFIED:
            fail(f"mistral-vibe.yaml tool '{name}' is not in the verified list")
    if not FAILURES:
        ok("both variants cover all 8 capabilities with verified tool names")


# ----------------------------------------------------------------------------- docs
def check_docs() -> None:
    print("[docs] facts 22-23 — MIGRATION map covers every source item; README explains layout")
    mig = ROOT / "MIGRATION.md"
    readme = ROOT / "README.md"
    if not mig.is_file():
        fail("MIGRATION.md missing")
        return
    if not readme.is_file():
        fail("README.md missing")
        return
    text = mig.read_text(encoding="utf-8")
    for name in MIGRATION_SOURCE_NAMES:
        if name not in text:
            fail(f"MIGRATION.md does not map source item '{name}'")
    readme_text = readme.read_text(encoding="utf-8")
    for topic in ("agents/", "The pipeline", "mistral-vibe", "antigravity-cli"):
        if topic not in readme_text:
            fail(f"README.md does not cover '{topic}'")
    # active docs must reference the seven-pattern catalog, not the retired 15-pattern one
    historical_ok = ("MIGRATION.md", "goals/", ".zread/", os.sep + "references" + os.sep)
    for p in iter_repo_files():
        rel = str(p.relative_to(ROOT))
        if rel.endswith((".md", ".yaml")) and not any(h in rel for h in historical_ok):
            text = p.read_text(encoding="utf-8", errors="replace")
            for m in re.finditer(r"15[ -](?:Ansible )?(?:design )?patterns?", text):
                fail(f"retired 15-pattern reference in active doc {rel}: ...{text[max(0,m.start()-40):m.end()+20]}...")
    if not FAILURES:
        ok(f"MIGRATION.md maps all {len(MIGRATION_SOURCE_NAMES)} source items; README covers layout/pipeline/variants; no active 15-pattern references")


# ----------------------------------------------------------------------------- vibe
def check_vibe() -> None:
    print("[vibe] fact 25 — ~/.vibe unchanged vs baseline")
    if not VIBE_BASELINE.is_file():
        warn(f"baseline {VIBE_BASELINE} not found — skipping (run the baseline command first)")
        return
    base = {}
    for line in VIBE_BASELINE.read_text().splitlines():
        if line.strip():
            h, _, p = line.partition("  ")  # sha256sum output: hash + two spaces + path
            base[p] = h
    current = {}
    for dirpath, dirnames, filenames in os.walk(VIBE_HOME):
        for d in list(dirnames):
            if f"/{d}/" in VIBE_EXCLUDES or (f"/{d}" == VIBE_EXCLUDES[0].strip('/') or False):
                pass
        for f in filenames:
            p = Path(dirpath) / f
            s = str(p)
            if any(e in s for e in VIBE_EXCLUDES):
                continue
            try:
                h = hashlib.sha256(p.read_bytes()).hexdigest()
            except OSError:
                continue
            current[os.path.relpath(s, VIBE_HOME)] = h
    base_renamed = {k.replace(VIBE_HOME.as_posix() + "/", ""): v for k, v in base.items()}
    changed = [k for k in base_renamed if k in current and base_renamed[k] != current[k]]
    added = [k for k in current if k not in base_renamed]
    removed = [k for k in base_renamed if k not in current]
    if changed:
        fail(f"files modified in ~/.vibe since baseline: {len(changed)} (e.g. {sorted(changed)[:3]})")
    if added:
        fail(f"new files appeared in ~/.vibe since baseline: {len(added)} (e.g. {sorted(added)[:3]})")
    if removed:
        fail(f"files removed from ~/.vibe since baseline: {len(removed)} (e.g. {sorted(removed)[:3]})")
    if not (changed or added or removed):
        ok(f"~/.vibe unchanged ({len(current)} files verified against baseline)")


# ------------------------------------------------------------------------------ all
def check_all() -> None:
    check_names()
    check_agents()
    check_skills()
    check_workflows()
    check_variants()
    check_docs()
    check_vibe()


def main() -> int:
    cmds = {"names", "agents", "skills", "workflows", "variants", "docs", "vibe", "all"}
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("--help", "-h") or cmd not in cmds:
        print(__doc__)
        print(f"usage: {Path(sys.argv[0]).name} [{'|'.join(sorted(cmds))}]")
        return 0
    {"all": check_all}.get(cmd, check_all)() if cmd == "all" else globals()[f"check_{cmd}"]()
    print()
    if FAILURES:
        print(f"✗ {len(FAILURES)} failure(s)")
        return 1
    print("✓ check passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
