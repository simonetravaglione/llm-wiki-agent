#!/usr/bin/env python3
"""
Convert a source document to Markdown, picking the backend from the file type.

Usage:
    python tools/converter.py raw/book/my-book.pdf
    python tools/converter.py 1706.03762                    # arXiv ID
    python tools/converter.py https://arxiv.org/abs/1706.03762
    python tools/converter.py raw/notes/meeting.docx
    python tools/converter.py raw/book/my-book.pdf --backend marker
    python tools/converter.py raw/book/my-book.pdf -o raw/book/other-name.md

Backend selection (--backend auto, the default):
    .md               →  no conversion, the path is returned as-is
    arXiv ID / URL    →  arxiv2md      (same rule as pdf2md.py)
    .pdf              →  pymupdf4llm, or marker if pymupdf4llm is missing
    other extensions  →  markitdown

Output goes next to the source (<name>.md), except for arXiv inputs, which
follow pdf2md.py and land in raw/papers/<slug>.md.

The last line printed is always the path of the resulting .md, so callers
can read it directly.
"""

import sys
import argparse
from pathlib import Path

from pdf2md import (
    extract_arxiv_id,
    check_dependency,
    convert_arxiv,
    convert_marker,
    convert_pymupdf,
    resolve_output,
)
from ingest import convert_to_md as convert_markitdown, CONVERTIBLE_EXTENSIONS

REPO_ROOT = Path(__file__).parent.parent

# Below this, a PDF conversion probably came out of a scanned document
# that the current backend could not read.
THIN_OUTPUT_CHARS = 500


def pick_backend(suffix: str) -> str:
    """Choose a backend for a non-arXiv, non-markdown file."""
    if suffix == ".pdf":
        if check_dependency("pymupdf4llm"):
            return "pymupdf4llm"
        if check_dependency("marker"):
            return "marker"
        print("Error: no PDF backend installed.")
        print("  Install with: pip install pymupdf4llm   # fast, native-text PDFs")
        print("             or: pip install marker-pdf    # complex/scanned PDFs")
        sys.exit(1)
    return "markitdown"


def convert(source: str, backend: str = "auto", output: str | None = None) -> Path:
    """Convert one source to markdown and return the path of the .md file."""
    src = Path(source)
    arxiv_id = extract_arxiv_id(source)

    if not arxiv_id and not src.exists():
        print(f"Error: file not found: {source}")
        sys.exit(1)

    # Already markdown — nothing to do
    if not arxiv_id and src.suffix.lower() == ".md":
        print(f"  already markdown: {src}")
        return src

    if backend == "auto":
        backend = "arxiv2md" if arxiv_id else pick_backend(src.suffix.lower())

    if backend == "arxiv2md" and not arxiv_id:
        print("Error: the arxiv2md backend needs an arXiv ID or URL, not a local file.")
        sys.exit(1)

    if backend == "markitdown" and src.suffix.lower() not in CONVERTIBLE_EXTENSIONS:
        print(f"Error: unsupported format: {src.suffix}")
        print(f"  Supported: {', '.join(sorted(CONVERTIBLE_EXTENSIONS))}")
        sys.exit(1)

    # Resolve the destination. Keep it absolute: the pdf2md backends print it
    # relative to REPO_ROOT, which only works on absolute paths.
    if arxiv_id:
        out = resolve_output(source, arxiv_id, output)
    elif output:
        out = Path(output)
    else:
        out = src.with_suffix(".md")
    out = out.resolve()

    print(f"  backend: {backend}")

    if backend == "arxiv2md":
        convert_arxiv(arxiv_id, out)
    elif backend == "marker":
        convert_marker(src, out)
    elif backend == "pymupdf4llm":
        convert_pymupdf(src, out)
    else:
        produced = convert_markitdown(src)
        if produced.resolve() != out:
            out.parent.mkdir(parents=True, exist_ok=True)
            produced.replace(out)

    if src.suffix.lower() == ".pdf" and out.stat().st_size < THIN_OUTPUT_CHARS:
        print(f"  warning: output is only {out.stat().st_size} bytes — the PDF may be "
              f"scanned. Retry with: --backend marker --force")

    return out


def main():
    parser = argparse.ArgumentParser(
        description="Convert a source document to Markdown",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("input", help="Path to a file, or an arXiv ID / URL")
    parser.add_argument("-o", "--output", help="Output .md path")
    parser.add_argument(
        "-b", "--backend",
        choices=["auto", "arxiv2md", "marker", "pymupdf4llm", "markitdown"],
        default="auto",
        help="Conversion backend (default: auto-detect from file type)",
    )
    args = parser.parse_args()

    out = convert(args.input, backend=args.backend, output=args.output)
    print(out)


if __name__ == "__main__":
    main()
