#!/usr/bin/env python3
"""Copy the shared Puddleton cast into every Bayes course figure.

The course keeps one story world: John, Ada, Kit and Dr Rosa, drawn once in
cast.svg. Every figure must still be a self-contained SVG, because the site
shows it with an <img> tag and an <img> cannot load symbols from another file.

A figure marks where the cast goes, inside its <defs>:

    <!-- cast:start -->
    <!-- cast:end -->

This script fills that block with exactly the symbols and markers the figure
uses (href="#john", url(#arrow), ...). Run it after drawing or editing figures:

    python3 mathematics/bayes-theorem/illustrations/build_figures.py          # all figures
    python3 mathematics/bayes-theorem/illustrations/build_figures.py a.svg    # just these
    python3 mathematics/bayes-theorem/illustrations/build_figures.py --check  # verify only

--check also verifies that every lesson's figures exist, are titled and
described, and draw from the cast, and that no figure is left unused.
"""
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
COURSE = HERE.parent
CAST = HERE / "cast.svg"
BLOCK = re.compile(r"(<!-- cast:start -->)(.*?)(\n[ \t]*<!-- cast:end -->)", re.S)
DEFINITION = re.compile(
    r'^[ \t]*<(symbol|marker) id="([\w-]+)".*?</\1>\n', re.S | re.M)
LESSON_FIGURE = re.compile(r"!\[Scene \d+\. [^\]]+\]\((images/[\w-]+\.svg)\)\{fig-alt=\"[^\"]{40,}\"\}")


def load_cast() -> dict[str, str]:
    return {m.group(2): m.group(0) for m in DEFINITION.finditer(CAST.read_text())}


def figures() -> list[Path]:
    return sorted((COURSE / "images").glob("*.svg"))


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


def check_lessons() -> None:
    """Every lesson figure exists, is described and uses the cast; none is orphaned."""
    shown = set()
    for lesson in sorted(COURSE.glob("[0-9][0-9]-*.qmd")):
        found = LESSON_FIGURE.findall(lesson.read_text())
        if len(found) < 3:
            raise SystemExit(f"{lesson.name}: needs 3+ captioned scenes with a fig-alt")
        shown.update(COURSE / name for name in found)
    for path in sorted(shown):
        if not path.is_file():
            raise SystemExit(f"Missing figure {path.name}")
        svg = path.read_text()
        if "<title" not in svg or "<desc" not in svg or not BLOCK.search(svg):
            raise SystemExit(f"{path.name}: needs <title>, <desc> and a cast block")
    unused = sorted(p.name for p in set(figures()) - shown)
    if unused:
        raise SystemExit(f"Figures no lesson shows: {', '.join(unused)}")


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
        check_lessons()
    print(f"{'Checked' if check_only else 'Built'} {len(targets)} figures"
          + ("" if check_only else f", updated {len(stale)}"))


if __name__ == "__main__":
    main()
