#!/usr/bin/env python3
"""Copy the shared Puddleton cast into every figure of the mathematics courses.

The Bayes and linear algebra courses share one story world: John, Ada, Kit
and Dr Rosa and their props, drawn once in cast.svg. Every figure must still
be a self-contained SVG, because the site shows it with an <img> tag and an
<img> cannot load symbols from another file.

A figure marks where the cast goes, inside its <defs>:

    <!-- cast:start -->
    <!-- cast:end -->

This script fills that block with exactly the symbols and markers the figure
uses (href="#john", url(#arrow), ...). Run it after drawing or editing figures:

    python3 mathematics/puddleton/build_figures.py          # all figures
    python3 mathematics/puddleton/build_figures.py a.svg    # just these
    python3 mathematics/puddleton/build_figures.py --check  # verify only

--check also verifies, for each course, that every lesson shows at least
three described scenes drawn from the cast, and that no figure is left unused.
"""
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
MATHEMATICS = HERE.parent
COURSES = ("bayes-theorem", "linear-algebra")
CAST = HERE / "cast.svg"
BLOCK = re.compile(r"(<!-- cast:start -->)(.*?)(\n[ \t]*<!-- cast:end -->)", re.S)
DEFINITION = re.compile(
    r'^[ \t]*<(symbol|marker) id="([\w-]+)".*?</\1>\n', re.S | re.M)
LESSON_FIGURE = re.compile(r"!\[Scene \d+\. [^\]]+\]\((images/[\w-]+\.svg)\)\{fig-alt=\"[^\"]{40,}\"\}")


def load_cast() -> dict[str, str]:
    return {m.group(2): m.group(0) for m in DEFINITION.finditer(CAST.read_text())}


def figures(course: str | None = None) -> list[Path]:
    courses = [course] if course else COURSES
    return sorted(p for c in courses for p in (MATHEMATICS / c / "images").glob("*.svg"))


def with_cast(svg: str, cast: dict[str, str]) -> str:
    if not BLOCK.search(svg):
        return svg
    used = set(re.findall(r'(?:href="#|url\(#)([\w-]+)', BLOCK.sub(r"\1\3", svg)))
    unknown = sorted(name for name in used if name not in cast and
                     f'id="{name}"' not in svg)
    if unknown:
        raise SystemExit(f"Unknown cast member(s): {', '.join(unknown)}")
    chosen = "".join(cast[name] for name in cast if name in used)
    return BLOCK.sub(lambda m: m.group(1) + "\n" + chosen.rstrip("\n") + m.group(3), svg)


def check_course(course: str) -> None:
    """Every lesson figure exists, is described and uses the cast; none is orphaned."""
    folder = MATHEMATICS / course
    shown = set()
    for lesson in sorted(folder.glob("[0-9][0-9]-*.qmd")):
        found = LESSON_FIGURE.findall(lesson.read_text())
        if len(found) < 3:
            raise SystemExit(f"{course}/{lesson.name}: needs 3+ captioned scenes with a fig-alt")
        shown.update(folder / name for name in found)
    # The course home may show a figure too (e.g. a toolkit scene); it needs no minimum.
    shown.update(folder / name for name in LESSON_FIGURE.findall((folder / "index.qmd").read_text()))
    for path in sorted(shown):
        if not path.is_file():
            raise SystemExit(f"Missing figure {course}/{path.name}")
        svg = path.read_text()
        if "<title" not in svg or "<desc" not in svg or not BLOCK.search(svg):
            raise SystemExit(f"{course}/{path.name}: needs <title>, <desc> and a cast block")
    unused = sorted(p.name for p in set(figures(course)) - shown)
    if unused:
        raise SystemExit(f"Figures no {course} lesson shows: {', '.join(unused)}")


def main() -> None:
    check_only = "--check" in sys.argv
    chosen = [Path(arg).resolve() for arg in sys.argv[1:] if arg != "--check"]
    targets = chosen or figures()
    cast = load_cast()
    stale = []
    for path in targets:
        old = path.read_text()
        new = with_cast(old, cast)
        if new != old:
            stale.append(path.name)
            if not check_only:
                path.write_text(new)
    if check_only:
        if stale:
            raise SystemExit("Figures out of date with cast.svg (run build_figures.py): "
                             + ", ".join(stale))
        for course in COURSES:
            check_course(course)
    print(f"{'Checked' if check_only else 'Built'} {len(targets)} figures"
          + ("" if check_only else f", updated {len(stale)}"))


if __name__ == "__main__":
    main()
