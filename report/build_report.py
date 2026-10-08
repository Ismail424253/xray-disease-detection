"""Combine report/chapters/*.md into a single Word file with Pandoc.

Usage (from the repository root):
    python report/build_report.py            # -> report/build/report.docx
    python report/build_report.py --pdf      # -> report/build/report.pdf (needs a LaTeX engine)

If report/template.docx exists (e.g. the department's Word template), its styles are used.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHAPTERS = sorted((HERE / "chapters").glob("*.md"))
BUILD = HERE / "build"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", action="store_true")
    args = ap.parse_args()

    if shutil.which("pandoc") is None:
        sys.exit("Pandoc not found. Install it from https://pandoc.org/installing.html")

    BUILD.mkdir(exist_ok=True)
    out = BUILD / ("report.pdf" if args.pdf else "report.docx")
    cmd = [
        "pandoc", *map(str, CHAPTERS),
        "--citeproc", f"--bibliography={HERE / 'references.bib'}",
        f"--resource-path={HERE / 'chapters'}",
        "--toc", "--number-sections",
        "-o", str(out),
    ]
    template = HERE / "template.docx"
    if template.exists() and not args.pdf:
        cmd.insert(-2, f"--reference-doc={template}")
    subprocess.run(cmd, check=True)
    print("Written:", out)


if __name__ == "__main__":
    main()
