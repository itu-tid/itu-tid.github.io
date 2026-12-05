#!/usr/bin/env python3
"""Typeset the notes as a book, in the parts and chapters book.md lays out.

    python3 tools/build-book.py          # the whole book
    python3 tools/build-book.py 1        # just Part I, to look at the typesetting
    python3 tools/build-book.py --watch  # rebuild on every change, until Ctrl-C

pandoc turns the notes into LaTeX, tools/book/preamble.tex dresses them as a
memoir book, and LuaLaTeX sets it. The weekly chapters stay on Chrome
(md-to-pdf.sh); a book wants what a browser cannot give: page numbers, running
heads, two-sided margins, chapter openings.

In the book a note is a section of its chapter. What every note carries for the
web -- the source link, the issue links -- is left out, and each note's Exam
Questions and References are gathered at the end of its chapter.

Output: ./pdf/Technical-Interaction-Design-book.pdf
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).parent.parent
SOURCE_URL = "https://github.com/itu-tid/itu-tid.github.io/blob/main"
OUT = ROOT / "pdf" / "Technical-Interaction-Design-book.pdf"


def parts_of_book():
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
                    sys.exit(f"build-book: book.md names {links[0]}, which does not exist")
                notes.append(path)
            elif line.strip():
                prose.append(line)
    return parts


LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)")
TRAILING = ("exam questions", "references")
# what a note may call its reading list; all of them end up in Further reading
READING = {"references", "reading", "read more", "for a deeper dive", "further reading"}
# A note's `## Appendix: …` sections are mechanics (dashboard clicks, a pull
# request walked through). The book moves them to its own last appendix, and
# leaves a pointer where they were: [(title, label, lines)]
APPENDICES = []
IMG_TAG = re.compile(r'<img\s[^>]*?src="([^"]+)"[^>]*>')
MEDIA = None   # set by main(): where images end up, in a form LaTeX can include


def media(src, note):
    """A path LaTeX can include for an image the note refers to: remote ones
    downloaded, SVG and WebP converted, everything absolute."""
    import hashlib
    name = hashlib.sha1(f"{note}:{src}".encode()).hexdigest()[:12]
    if re.match(r"^https?:", src):
        local = MEDIA / f"{name}.download"
        if not local.exists():
            subprocess.run(["curl", "-sfL", "-o", str(local), src], check=True)
        out = MEDIA / f"{name}.png"
        subprocess.run(["magick", str(local), str(out)], check=True)
        return out
    local = (note.parent / unquote(src)).resolve()
    if not local.exists():
        sys.exit(f"build-book: {note.relative_to(ROOT)} shows {src}, which does not exist")
    if local.suffix == ".svg":
        out = MEDIA / f"{name}.pdf"
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(out), str(local)], check=True)
        return out
    if local.suffix == ".webp":
        out = MEDIA / f"{name}.png"
        subprocess.run(["magick", str(local), str(out)], check=True)
        return out
    return local


def note_to_section(path, alone=False):
    """(body, exam questions, references) of one note, its headings two levels
    down so that its title is a \\section. A note that is its chapter's only
    one loses its title, which would only repeat the chapter's, and goes one
    level down instead, so that its own sections are the chapter's."""
    rel = path.relative_to(ROOT).as_posix()
    text_of_note = path.read_text("utf-8")
    # the note's appendices, by the anchor GitHub gives them, with the label
    # each will get: a link to one becomes a page reference in the book, and
    # then no pointer is left where the appendix was
    ahead = [l[3:].strip() for l in text_of_note.splitlines()
             if l.lower().startswith("## appendix:")]
    anchors = {re.sub(r"[^a-z0-9 -]", "", t.lower()).replace(" ", "-"): f"appendix-{len(APPENDICES) + i + 1}"
               for i, t in enumerate(ahead)}
    cited = set()

    def relink(m):
        bang, text, target = m.groups()
        if bang:
            return f"![{text}]({media(target, path)})"
        if target.startswith("#") and target[1:] in anchors:
            label = anchors[target[1:]]
            cited.add(label)
            if text.lower() in ("appendix", "the appendix", "an appendix"):
                return (f"Appendix `\\ref{{{label}}}`{{=latex}}, "
                        f"on page `\\pageref{{{label}}}`{{=latex}},")
            return (f"{text} (Appendix `\\ref{{{label}}}`{{=latex}}, "
                    f"page `\\pageref{{{label}}}`{{=latex}})")
        if re.match(r"^(https?:|mailto:|#)", target):
            return m.group(0)
        p, _, anchor = target.partition("#")
        full = (path.parent / unquote(p)).resolve().relative_to(ROOT.resolve()).as_posix()
        return f"[{text}]({SOURCE_URL}/{full}" + (f"#{anchor}" if anchor else "") + ")"

    body, trailing, current, fence = [], {k: [] for k in TRAILING}, None, False
    for line in text_of_note.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        elif not fence:
            if line.startswith("## "):
                name = line[3:].strip().lower()
                name = "references" if name in READING else name
                current = name if name in TRAILING else None
                if name.startswith("appendix:"):
                    title = line[3:].strip()[len("appendix:"):].strip()
                    title = title[0].upper() + title[1:]
                    label = f"appendix-{len(APPENDICES) + 1}"
                    APPENDICES.append((title, label, [f"### {title} {{#{label}}}", ""]))
                    if label not in cited:
                        body += ["", f"*In detail: Appendix `\\ref{{{label}}}`{{=latex}}, "
                                     f"{title}, on page `\\pageref{{{label}}}`{{=latex}}.*", ""]
                    current = "appendix"
                    continue
                if current:
                    continue
            if alone and line.startswith("# "):
                continue
            if line.startswith("#"):
                line = ("#" if current == "appendix" or alone else "##") + line
            line = IMG_TAG.sub(lambda m: f"![]({m.group(1)})", line)
            line = LINK.sub(relink, line)
            # the same page break the weekly PDFs honor, written the same way
            line = re.sub(r'<div class="page-break"></div>', lambda m: "\n```{=latex}\n\\clearpage\n```\n", line)
        if current == "appendix":
            APPENDICES[-1][2].append(line)
        else:
            (trailing[current] if current else body).append(line)
    return "\n".join(body), trailing["exam questions"], trailing["references"]


def exam_list(lines, start):
    """A note's `### 1. Question` headings (now `#####`) become one numbered
    list, continuing the chapter's count; what follows a question stays with it."""
    out, n = [], start
    for line in lines:
        # the same, written as plain lists under bold group titles
        item = re.match(r"^\d+\.\s+(.*)", line)
        group = re.match(r"^\*\*(.+)\*\*\s*$", line)
        if group:
            out += ["", "`\\noindent`{=latex}" + line.strip(), ""]
            continue
        if item:
            n += 1
            out.append(f"{n}. {item.group(1).strip()}")
            continue
        m = re.match(r"^#+\s*(\d+\.\s*)?(.*)", line)
        if line.startswith("#") and m and not m.group(1):
            # an unnumbered heading groups the questions after it
            out += ["", f"`\\noindent`{{=latex}}**{m.group(2).strip()}**", ""]
            continue
        if line.startswith("#") and m:
            n += 1
            out.append(f"{n}. {m.group(2).strip()}")
        elif out:
            out.append(("    " + line) if line.strip() else "")
    return out, n


def chapter_markdown(title, prose, notes):
    title = re.sub(r"^[0-9A-Z]+ · ", "", title)
    md = [f"## {title}", ""]
    if prose:   # set small, under the chapter title, by \chapterlede
        md += ["```{=latex}", "\\begin{chapterlede}", "```", "", *prose, "",
               "```{=latex}", "\\end{chapterlede}", "```", ""]
    exams, refs, n = [], [], 0
    for note in notes:
        body, exam, ref = note_to_section(note, alone=len(notes) == 1)
        md += [body, ""]
        if any(l.strip() for l in exam):
            lst, n = exam_list(exam, n)
            exams += lst + [""]
        if any(l.strip() for l in ref):
            refs += [l for l in ref if l.strip()] + [""]
    if exams:
        # ragged right: a question full of code would otherwise be stretched to the margin
        md += ["### Exam questions {.unnumbered}", "", "```{=latex}", "\\begingroup\\raggedright", "```", "",
               *exams, "", "```{=latex}", "\\par\\endgroup", "```", ""]
    if refs:
        md += ["### Further reading {.unnumbered}", "", *refs]
    return "\n".join(md)


# memoir's own title page and contents, rather than pandoc's \\maketitle, which
# puts the title at the top of the page the contents then follow on.
TITLE_PAGE = r"""```{=latex}
\frontmatter
\begin{titlingpage}
\vspace*{55mm}
{\sffamily\color{inksoft}\large IT University of Copenhagen\par}
\vspace{8mm}
{\sffamily\bfseries\fontsize{34}{38}\selectfont Technical\\Interaction Design\par}
\vspace{8mm}
{\large Building a web app with React,\\from components to a live backend\par}
\vfill
{\sffamily\large Mircea Lungu\par}
\vspace{2mm}
{\sffamily\color{inksoft} Autumn 2026\par}
\end{titlingpage}
\cleardoublepage
\tableofcontents*
\mainmatter
```
"""


def main(wanted):
    global MEDIA
    build = Path(tempfile.mkdtemp(prefix="tid-book-"))
    MEDIA = build / "media"
    MEDIA.mkdir()
    parts = parts_of_book()
    md, resource = [TITLE_PAGE], {str(ROOT)}
    for p, (part, chapters) in enumerate(parts, 1):
        if wanted and p not in wanted:
            continue
        if part.lower().startswith("appendi"):
            md += ["```{=latex}", "\\appendix", "\\appendixpage", "```", ""]
        else:
            md += [f"# {re.sub(r'^Part [IVX]+ · ', '', part)}", ""]
        for chapter, prose, notes in chapters:
            md += [chapter_markdown(chapter, prose, notes), ""]
            for n in notes:
                resource |= {str(n.parent), str(n.parent / "images")}
    if APPENDICES:   # gathered from the notes while their chapters were written
        if not any(p.lower().startswith("appendi") for i, (p, _) in enumerate(parts, 1)
                   if not wanted or i in wanted):
            md += ["```{=latex}", "\\appendix", "```", ""]
        md += ["## The details", ""]
        for _, _, lines in APPENDICES:
            md += lines + [""]

    (build / "book.md").write_text("\n".join(md), "utf-8")
    shutil.copy(ROOT / "tools/book/preamble.tex", build)
    subprocess.run([
        "pandoc", "book.md", "-o", "book.tex", "--standalone",
        "-f", "gfm+attributes+raw_attribute+footnotes+smart",
        "--top-level-division=part", "--number-sections",
        "--resource-path", ":".join(sorted(resource)),
        "--syntax-highlighting", "tango",
        "-V", "documentclass=memoir",
        "-V", "classoption=11pt,twoside,openright,a4paper",
        "-H", "preamble.tex",
        "-M", "pagetitle=Technical Interaction Design",
        # pandoc's template sets the link colors itself, after our preamble, so
        # they are set here: web links in the accent color, references within
        # the book (contents, appendix pointers) in the text color
        "-V", "colorlinks=true", "-V", "urlcolor=accent", "-V", "linkcolor=black",
        "-V", "toccolor=black", "-V", "citecolor=accent",
        "--lua-filter", str(ROOT / "tools/book/table-widths.lua"),
    ], check=True, cwd=build)
    for _ in range(2):   # twice, so the contents and running heads settle
        r = subprocess.run(["lualatex", "-interaction=nonstopmode", "-halt-on-error", "book.tex"],
                           cwd=build, capture_output=True, text=True)
        if r.returncode:
            print(r.stdout[-3000:])
            sys.exit(f"build-book: lualatex failed, see {build}/book.log")
    log = (build / "book.log").read_text("utf-8", errors="replace")
    missing = sorted(set(re.findall(r"Missing character: There is no (\S+)", log)))
    if missing:
        print("  missing glyphs:", " ".join(missing))
    OUT.parent.mkdir(exist_ok=True)
    shutil.copy(build / "book.pdf", OUT)
    print(f"{OUT}  (built in {build})")


def watch(wanted):
    """Rebuild whenever a note, book.md or the typesetting changes. Polls rather
    than depending on fswatch; a build takes long enough that two seconds of
    latency does not matter."""
    import time

    def stamp():
        files = [ROOT / "book.md", *ROOT.glob("tools/book/*"), Path(__file__),
                 *ROOT.glob("Lectures/**/*.md"), *ROOT.glob("TopUps/*.md"), *ROOT.glob("*.md")]
        return max(f.stat().st_mtime for f in files if f.exists())

    seen = None
    while True:
        now = stamp()
        if now != seen:
            seen = now
            print(time.strftime("%H:%M:%S"), "building…", flush=True)
            r = subprocess.run([sys.executable, __file__, *map(str, sorted(wanted))])
            print(time.strftime("%H:%M:%S"), "done" if r.returncode == 0 else "FAILED", flush=True)
            APPENDICES.clear()
        time.sleep(2)


if __name__ == "__main__":
    args = sys.argv[1:]
    wanted = {int(a) for a in args if a != "--watch"}
    watch(wanted) if "--watch" in args else main(wanted)
