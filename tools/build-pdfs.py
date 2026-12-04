#!/usr/bin/env python3
"""Render one PDF chapter per week, from the notes the syllabus names.

    export TID_VAULT="…/Megavault/teaching/technical interaction design/"
    python3 tools/build-pdfs.py                     # every week
    python3 tools/build-pdfs.py 1 2                 # just these
    python3 tools/build-pdfs.py --changed a.md b.md # whichever weeks use those notes
    python3 tools/build-pdfs.py --book              # book.md's chapters as one, into ./pdf

The week -> notes mapping is not written down here. It is read out of the
syllabus's `GH:` rows, the same source that decides what the published page
says, so a note that moves between weeks moves its chapter with it and there is
no second list to forget to update.

Output goes to $TID_PDF_OUT if set and to ./pdf otherwise, as Week-NN.pdf --
the week number and nothing else. The title used to be in the filename, which
read better in a downloads folder and broke every link the moment a week was
retitled: learnIT, a student's bookmark, and the "latest version" link printed
inside every earlier copy of that same chapter. Titles live in chapters.json
next to the PDFs, which is what the index page reads.

The chapters are never committed: a rebuilt PDF is a megabyte of new binary,
and fourteen of them every time a note changes would bury the history.

Weeks whose notes all live on learnIT produce nothing, and say so.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).parent.parent))
import build  # noqa: E402  -- reuse the syllabus parser rather than a second one

ROOT = Path(__file__).parent.parent
OUT = Path(os.environ.get("TID_PDF_OUT") or ROOT / "pdf")
SUBTITLE = "Technical Interaction Design · ITU · Autumn 2026"


def weeks():
    """(number, title, [note paths]) for every week that has notes in the repo."""
    doc = build.parse(build.staff_only(build.expand(build.SRC.read_text("utf-8")), keep=True))
    for heading, body in doc["weeks"]:
        m = re.match(r"Week 0*(\d+) · ", heading)
        if not m:
            continue
        prose = [ln.strip() for ln in body if ln.strip() and not ln.strip().startswith("- ")]
        title = prose[0].strip("* ")
        gh = dict(build.fields(body)).get("GH", "")
        notes, seen = [], set()
        for target in re.findall(r"\]\(([^)]+)\)", gh):
            path = ROOT / unquote(target.split("#")[0])
            # a link to a folder means every note in it, in name order -- that is
            # how the syllabus points at the ten heuristic counterexamples
            found = sorted(path.glob("*.md")) if path.is_dir() else [path]
            for f in found:
                if f.suffix == ".md" and f.exists() and f not in seen:
                    seen.add(f)
                    notes.append(f)
        yield int(m.group(1)), title, notes


def weeks_using(paths):
    """Week numbers whose chapter includes any of these notes."""
    targets = {Path(p).resolve() for p in paths}
    return {num for num, _, notes in weeks()
            if targets & {n.resolve() for n in notes}}


def chapters_of_book():
    """[(part, [(chapter, [prose lines], [note paths])])] read out of book.md.

    `##` is a part, `###` a chapter, the links in a chapter's list are its notes
    and any other line under a chapter is printed on its opening page.
    """
    parts = []
    for line in (ROOT / "book.md").read_text("utf-8").splitlines():
        if line.startswith("## "):
            parts.append((line[3:].strip(), []))
        elif line.startswith("### ") and parts:
            parts[-1][1].append((line[4:].strip(), [], []))
        elif parts and parts[-1][1]:
            _, prose, notes = parts[-1][1][-1]
            links = re.findall(r"\]\(([^)]+\.md)\)", line)
            if line.lstrip().startswith("- ") and links:
                path = ROOT / unquote(links[0])
                if not path.exists():
                    sys.exit(f"build-pdfs: book.md names {links[0]}, which does not exist")
                notes.append(path)
            elif line.strip():
                prose.append(line)
    return parts


def book():
    """The notes as one book, in the parts and chapters book.md lays out.

    Written to ./pdf rather than $TID_PDF_OUT, deliberately: the per-week
    chapters are what students are given, and this is the same text reordered
    by topic. Each part and chapter gets an opening page, generated here; the
    notes keep their own titles, one level down (BOOK=1 tells md-to-pdf).
    """
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    files, count = [], 0
    for p, (part, chapters) in enumerate(chapters_of_book(), 1):
        divider = tmp / f"{p:02d}-part.md"
        divider.write_text(f"<!-- book-divider -->\n# {part} {{#part-{p} .part}}\n", "utf-8")
        files.append(divider)
        for c, (chapter, prose, notes) in enumerate(chapters, 1):
            divider = tmp / f"{p:02d}-{c:02d}-chapter.md"
            divider.write_text("<!-- book-divider -->\n# " + chapter + "\n\n"
                               + "\n".join(prose) + "\n", "utf-8")
            files.append(divider)
            files.extend(notes)
            count += len(notes)
    target = ROOT / "pdf" / "Technical-Interaction-Design.pdf"
    target.parent.mkdir(exist_ok=True)
    subprocess.run(
        [str(ROOT / "tools/md-to-pdf.sh"), str(target),
         "Technical Interaction Design", SUBTITLE, *map(str, files)],
        check=True, cwd=ROOT, env={**os.environ, "BOOK": "1"})
    print(f"\n{count} notes into one book at {target}")


def main(wanted):
    if not os.environ.get("TID_VAULT"):
        sys.exit("build-pdfs: set TID_VAULT — the syllabus source lives in the vault")
    OUT.mkdir(exist_ok=True)
    built = skipped = 0
    for num, title, notes in weeks():
        if wanted and num not in wanted:
            continue
        if not notes:
            print(f"  week {num:2}  — no notes in the repo (learnIT only), skipped")
            skipped += 1
            continue
        target = OUT / f"Week-{num:02d}.pdf"
        subprocess.run(
            [str(ROOT / "tools/md-to-pdf.sh"), str(target),
             f"Week {num} · {re.sub(r'[*]', '', title)}", SUBTITLE, *map(str, notes)],
            check=True, cwd=ROOT)
        built += 1
    # A week that drops out of the syllabus would otherwise leave its chapter
    # sitting there forever, and the index lists whatever is in the directory.
    # This also sweeps up the old title-bearing filenames. Expected covers every
    # week rather than the ones just built, so a --changed run cleans up too.
    chapters = [{"week": n, "title": re.sub(r"[*]", "", t), "file": f"Week-{n:02d}.pdf"}
                for n, t, notes in sorted(weeks()) if notes]
    for stale in sorted(set(OUT.glob("Week-*.pdf")) - {OUT / c["file"] for c in chapters}):
        stale.unlink()
        print(f"  removed {stale.name} — no week produces it any more")

    # The index page needs the titles, which are no longer in the filenames.
    (OUT / "chapters.json").write_text(
        json.dumps(chapters, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"\n{built} chapter(s) written to {OUT}, {skipped} week(s) skipped")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--book":
        book()
    elif args and args[0] == "--changed":
        if not os.environ.get("TID_VAULT"):
            sys.exit("build-pdfs: set TID_VAULT — the syllabus source lives in the vault")
        affected = weeks_using(args[1:])
        if not affected:
            print("build-pdfs: nothing changed that any chapter uses")
            sys.exit(0)
        main(affected)
    else:
        main({int(a) for a in args})
