#!/usr/bin/env python3
"""
Chunk ISTGrayIAC PDFs into parent/child chunks for retrieval.
Parent: max 4000 chars, Child: max 512 chars
Delimiters: \n\n, \n, ., ?, !, , , ,, (comma-separated)
Output: references/chunks/
"""

import pymupdf
import re
from pathlib import Path
import json

# Delimiters from user spec (comma-separated string with actual newlines)
DELIMITER_STR = "\n\n,\n,.,?,!, ,"
PARENT_MAX = 4000
CHILD_MAX = 512

def parse_delimiters(s: str) -> list[str]:
    """Parse comma-separated delimiter string with literal \n for newlines."""
    # Split by comma, then unescape \n
    parts = s.split(",")
    delimiters = []
    for p in parts:
        # Replace literal \n with actual newline
        p = p.replace("\\n", "\n")
        if p:  # Skip empty
            delimiters.append(p)
    return delimiters

DELIMITERS = parse_delimiters(DELIMITER_STR)
print(f"Delimiters: {[repr(d) for d in DELIMITERS]}")

def split_by_delimiters(text: str, delimiters: list[str], max_chunk: int) -> list[str]:
    """Recursively split text by delimiters until chunks <= max_chunk."""
    if len(text) <= max_chunk:
        return [text.strip()] if text.strip() else []
    
    # Try each delimiter in order
    for delim in delimiters:
        if delim in text:
            parts = text.split(delim)
            # Reconstruct with delimiter preserved (for sentence/para boundaries)
            chunks = []
            current = ""
            for i, part in enumerate(parts):
                candidate = current + part
                if i < len(parts) - 1:  # Add delimiter back
                    candidate += delim
                
                if len(candidate) > max_chunk and current:
                    # Recursively split current
                    chunks.extend(split_by_delimiters(current.rstrip(delim), delimiters, max_chunk))
                    current = part + (delim if i < len(parts) - 1 else "")
                else:
                    current = candidate
            
            if current:
                chunks.extend(split_by_delimiters(current, delimiters, max_chunk))
            
            # Filter and return
            result = [c.strip() for c in chunks if c.strip()]
            if result:
                return result
    
    # Fallback: hard split at max_chunk
    return [text[i:i+max_chunk].strip() for i in range(0, len(text), max_chunk) if text[i:i+max_chunk].strip()]

def chunk_pdf(pdf_path: Path) -> dict:
    """Extract and chunk a single PDF."""
    doc = pymupdf.open(pdf_path)
    full_text = "\n".join(page.get_text() for page in doc)
    doc.close()
    
    # Parent chunks
    parent_chunks = split_by_delimiters(full_text, DELIMITERS, PARENT_MAX)
    
    # Child chunks for each parent
    all_children = []
    for i, parent in enumerate(parent_chunks):
        children = split_by_delimiters(parent, DELIMITERS, CHILD_MAX)
        for j, child in enumerate(children):
            all_children.append({
                "parent_idx": i,
                "child_idx": j,
                "text": child,
                "char_count": len(child)
            })
    
    return {
        "source": pdf_path.name,
        "full_text_chars": len(full_text),
        "parent_chunks": [
            {"idx": i, "text": p, "char_count": len(p), "children": []}
            for i, p in enumerate(parent_chunks)
        ],
        "child_chunks": all_children
    }

def main():
    pdf_dir = Path("/tmp/ISTGrayIAC")
    output_dir = Path(__file__).parent.parent / "references" / "chunks"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    pdfs = list(pdf_dir.glob("*.pdf"))
    print(f"Found {len(pdfs)} PDFs")
    
    all_results = {}
    for pdf in pdfs:
        print(f"\nProcessing {pdf.name}...")
        result = chunk_pdf(pdf)
        all_results[pdf.name] = result
        
        # Save individual file
        out_file = output_dir / f"{pdf.stem}_chunks.json"
        out_file.write_text(json.dumps(result, indent=2))
        print(f"  Parents: {len(result['parent_chunks'])}, Children: {len(result['child_chunks'])}")
        print(f"  Saved to {out_file}")
    
    # Save combined index
    index = {
        "config": {
            "parent_max_chars": PARENT_MAX,
            "child_max_chars": CHILD_MAX,
            "delimiters": DELIMITER_STR
        },
        "pdfs": {name: {
            "source": r["source"],
            "full_text_chars": r["full_text_chars"],
            "parent_count": len(r["parent_chunks"]),
            "child_count": len(r["child_chunks"])
        } for name, r in all_results.items()}
    }
    (output_dir / "index.json").write_text(json.dumps(index, indent=2))
    print(f"\nIndex saved to {output_dir / 'index.json'}")

if __name__ == "__main__":
    main()