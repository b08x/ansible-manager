---
name: ist-gray-iac-ansible
description: "Find Ansible best/bad practices from the ISTGreyIAC grey literature review (56 sources, 2015–2019), with a query CLI and chunked source extracts. Use to justify, review, or discover Ansible practices."
license: MIT
metadata:
  author: b08x
  version: "0.1.0"
  category: ansible
  upstream: "https://github.com/IndikaKuma/ISTGrayIAC"
---

# ISTGrayIAC Ansible Practices for Practitioners

This skill applies the ISTGrayIAC grey literature review (https://github.com/IndikaKuma/ISTGrayIAC) when writing Ansible code. The replication package contains 56 sources (2015–2019), 8 best-practice categories, and Ansible-specific atomic practices with source extracts — use it to justify, review, or discover Ansible practices.

## When to Use

- Code review: "Is this Ansible task naming consistent with established practices?"
- Authoring: "What are the recommended Ansible variable naming patterns?"
- Refactoring: "Which Ansible practices prevent configuration drift?"
- Learning: "Show me all version-control practices for Ansible"
- Justification: "Give me a source extract for 'Name tasks' to cite in a PR"

## Prerequisites and Setup

- Python 3.8+ with `pymupdf` (`pip install pymupdf`)
- The review repo cloned once: `git clone https://github.com/IndikaKuma/ISTGrayIAC.git`

## Query CLI

```bash
python3 -m ist_gray_iac.query --tool ansible --list                # all Ansible atomic practices
python3 -m ist_gray_iac.query --tool ansible --practice "Name tasks"   # extracts for one practice
python3 -m ist_gray_iac.query --tool ansible --category "Testing"      # browse by category
python3 -m ist_gray_iac.query --source S48                            # source metadata
```

## Procedure: Apply During Ansible Code Review

1. **Identify the pattern** in the code (e.g., unnamed tasks, hardcoded secrets)
2. **Query the taxonomy** for relevant practices (commands above)
3. **Read the extract** — verbatim quotes from sources S48, S50, S55, etc.
4. **Cite the source** — trace the source ID for URL, venue, year
5. **Reference in PR** — "Per S48 (Ansible best practices, 2018): 'Always name your plays and tasks...'"

## The 8 Best-Practice Categories (Ansible-relevant)

| # | Practice | Ansible Subcategories |
|---|----------|----------------------|
| 1 | Write IaC for people, not computers | Name tasks and variables consistently, omit superfluous info, prefix variables with context |
| 2 | Don't Repeat Yourself | Decompose playbooks by roles, separate infra from app deploy, use Galaxy roles |
| 3 | Let the IaC tools do the work | Tags for speed/debug (not control flow), Galaxy for sharing |
| 4 | Make incremental changes | Incremental configuration, configuration data sources |
| 5 | Prevent avoidable mistakes | Codify everything, version everything, vault for secrets, idempotence |
| 6 | Plan for unavoidable mistakes | Test with emulated env (Molecule/containers/Vagrant), fail fast on failed tasks |
| 7 | Document little but well | Code as documentation, README per role |
| 8 | Organize repositories well | Repo structure, environment separation |

Full practice list with source IDs and verbatim extracts: [references/ansible-practices.md](references/ansible-practices.md); Ansible-relevant source table (S46–S57): [references/ansible-sources.md](references/ansible-sources.md).

## Pitfalls

- **PDF tables extract poorly** — use the query script, not raw `pymupdf`
- **Bad practices only in Atomic PDF** — no separate taxonomy table; search extracts
- **Ansible column is sparse** — many practices are language-agnostic (apply to all tools)
- **Sources 2015–2019** — some URLs dead; check Wayback Machine
- **Atlas.ti project not queryable** — requires proprietary GUI

## Scripts and References

- [scripts/query_taxonomy.py](scripts/query_taxonomy.py) — the CLI (`--tool ansible`, `--practice`, `--category`, `--source`, `--list`)
- [scripts/chunk_pdfs.py](scripts/chunk_pdfs.py) — regenerate chunks if the PDFs change
- [references/chunks/index.json](references/chunks/index.json) — chunk index (5 PDFs, 45 parents, 284 children) with `references/chunks/*.json` parent/child chunks
