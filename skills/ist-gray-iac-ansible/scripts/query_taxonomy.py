#!/usr/bin/env python3
"""
ISTGrayIAC Ansible Practice Query Tool

Queries the replication package PDFs for Ansible-specific best/bad practices.
Usage:
  python3 query_taxonomy.py --tool ansible --list
  python3 query_taxonomy.py --tool ansible --practice "Name tasks"
  python3 query_taxonomy.py --tool ansible --category "Testing"
  python3 query_taxonomy.py --source S48
"""

import argparse
import re
import sys
from pathlib import Path

try:
    import pymupdf
except ImportError:
    print("Error: pymupdf not installed. Run: pip install pymupdf", file=sys.stderr)
    sys.exit(1)

import os

def find_pdf_dir() -> Path:
    """Find the directory containing the ISTGrayIAC PDFs."""
    # Check common locations
    candidates = [
        Path.cwd(),  # Current working directory
        Path(os.environ.get("ISTGRAYIAC_PATH", "")),  # Env var
        Path("/tmp/ISTGrayIAC"),  # Common clone location
        Path.home() / "ISTGrayIAC",  # Home directory
        Path(__file__).parent.parent.parent.parent / "ISTGrayIAC",  # Relative to skill
    ]
    for c in candidates:
        if c and (c / "Best_Bad Practices Taxonomies Tables.pdf").exists():
            return c
    # Fallback: return cwd, let pymupdf raise clear error
    return Path.cwd()

PDF_DIR = find_pdf_dir()

TAXONOMY_PDF = PDF_DIR / "Best_Bad Practices Taxonomies Tables.pdf"
ATOMIC_PDF = PDF_DIR / "Atomic Best_Bad Practices With Extracts From Sources.pdf"
SOURCE_PDF = PDF_DIR / "Source Table.pdf"

ANSIBLE_SOURCES = {f"S{i}" for i in range(46, 58)}  # S46-S57


def extract_text(pdf_path: Path) -> str:
    """Extract all text from a PDF."""
    doc = pymupdf.open(pdf_path)
    text = []
    for page in doc:
        text.append(page.get_text())
    doc.close()
    return "\n".join(text)


def load_taxonomy() -> str:
    return extract_text(TAXONOMY_PDF)


def load_atomic() -> str:
    return extract_text(ATOMIC_PDF)


def load_sources() -> str:
    return extract_text(SOURCE_PDF)


def find_practice_in_taxonomy(practice_name: str, tool: str = "ansible") -> list[str]:
    """Find a practice in the taxonomy tables and return relevant lines."""
    text = load_taxonomy()
    lines = text.split("\n")
    results = []
    in_ansible_section = False
    
    for i, line in enumerate(lines):
        # Detect Ansible column headers
        if "Ansible" in line and ("Name" in line or "Sources" in line):
            in_ansible_section = True
        
        # Look for practice name (fuzzy match)
        if practice_name.lower() in line.lower():
            # Get context: 5 lines before and after
            start = max(0, i - 5)
            end = min(len(lines), i + 10)
            context = lines[start:end]
            results.append("\n".join(context))
    
    return results


def find_atomic_extracts(practice_name: str, tool: str = "ansible") -> list[str]:
    """Find verbatim extracts for a practice from Atomic Practices PDF."""
    text = load_atomic()
    lines = text.split("\n")
    results = []
    
    for i, line in enumerate(lines):
        if practice_name.lower() in line.lower():
            # Get surrounding context
            start = max(0, i - 3)
            end = min(len(lines), i + 20)
            context = lines[start:end]
            results.append("\n".join(context))
    
    return results


def find_source_metadata(source_id: str) -> list[str]:
    """Find source metadata from Source Table."""
    text = load_sources()
    lines = text.split("\n")
    results = []
    
    for i, line in enumerate(lines):
        if line.strip().startswith(f"[{source_id}]") or f" {source_id} " in line:
            start = max(0, i - 2)
            end = min(len(lines), i + 5)
            context = lines[start:end]
            results.append("\n".join(context))
    
    return results


def list_ansible_practices() -> list[str]:
    """List all Ansible-specific practices from taxonomy."""
    text = load_taxonomy()
    practices = []
    for line in text.split("\n"):
        line_stripped = line.strip()
        # Look for lines with Ansible and practice keywords
        if "Ansible" in line_stripped and len(line_stripped) > 10:
            # Filter out column headers and keep practice entries
            if any(kw in line_stripped.lower() for kw in [
                "name", "variable", "role", "task", "vault", "test", "galaxy", 
                "template", "tag", "quoting", "prefix", "consistent", "decompose",
                "separate", "incremental", "codify", "version", "immutable", 
                "idempotent", "secret", "debug", "lint", "molecule", "vagrant",
                "container", "readme", "document", "structure", "environment"
            ]):
                practices.append(line_stripped)
    # Deduplicate
    seen = set()
    unique = []
    for p in practices:
        if p not in seen:
            seen.add(p)
            unique.append(p)
    return unique


def list_by_category(category: str) -> list[str]:
    """List practices by category (e.g., Testing, Naming)."""
    text = load_taxonomy()
    results = []
    for line in text.split("\n"):
        if category.lower() in line.lower() and "Ansible" in line:
            results.append(line.strip())
    return results


def main():
    parser = argparse.ArgumentParser(description="Query ISTGrayIAC Ansible practices")
    parser.add_argument("--tool", default="ansible", choices=["ansible"], help="Tool to query (only ansible supported)")
    parser.add_argument("--practice", help="Practice name to search for")
    parser.add_argument("--category", help="Category to filter by (e.g., Testing, Naming)")
    parser.add_argument("--source", help="Source ID to look up (e.g., S48)")
    parser.add_argument("--list", action="store_true", help="List all Ansible practices")
    parser.add_argument("--extracts", action="store_true", help="Show verbatim extracts from Atomic PDF")
    
    args = parser.parse_args()
    
    if args.list:
        print("=== Ansible Practices from Taxonomy ===\n")
        for p in list_ansible_practices():
            if p:
                print(f"  - {p}")
        return
    
    if args.source:
        print(f"=== Source Metadata: {args.source} ===\n")
        for r in find_source_metadata(args.source):
            print(r)
            print("---")
        return
    
    if args.practice:
        print(f"=== Taxonomy Entry: {args.practice} ===\n")
        for r in find_practice_in_taxonomy(args.practice, args.tool):
            print(r)
            print("---")
        
        if args.extracts:
            print(f"\n=== Verbatim Extracts: {args.practice} ===\n")
            for r in find_atomic_extracts(args.practice, args.tool):
                print(r)
                print("---")
        return
    
    if args.category:
        print(f"=== Category: {args.category} ===\n")
        for r in list_by_category(args.category):
            print(f"  - {r}")
        return
    
    parser.print_help()

if __name__ == "__main__":
    main()
