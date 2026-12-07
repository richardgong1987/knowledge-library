#!/usr/bin/env python3
"""Copy the shared Maple Town cast into every fixed-income figure.

Every figure must be a self-contained SVG, because the site shows it with an
<img> tag and an <img> cannot load symbols from another file. Drawing Mia, Leo,
Grandpa Ben and the buildings once in cast.svg keeps them identical everywhere.

A figure marks where the cast goes, inside its <defs>:

    <!-- cast:start -->
    <!-- cast:end -->

This script fills that block with exactly the symbols and markers the figure
uses (href="#mia", url(#arrow), ...). Run it after drawing or editing figures:

    python3 finance/fixed-income/illustrations/build_figures.py          # all figures
    python3 finance/fixed-income/illustrations/build_figures.py a.svg    # just these
    python3 finance/fixed-income/illustrations/build_figures.py --check  # verify only
"""
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
FIXED_INCOME = HERE.parent
CAST = HERE / "cast.svg"
BLOCK = re.compile(r"(<!-- cast:start -->)(.*?)(\n[ \t]*<!-- cast:end -->)", re.S)
DEFINITION = re.compile(
    r'^[ \t]*<(symbol|marker) id="([\w-]+)".*?</\1>\n', re.S | re.M)


def load_cast() -> dict[str, str]:
    return {m.group(2): m.group(0) for m in DEFINITION.finditer(CAST.read_text())}


def figures() -> list[Path]:
    return sorted(p for p in FIXED_INCOME.rglob("images/*.svg"))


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
    if check_only and stale:
        raise SystemExit("Figures out of date with cast.svg (run build_figures.py): "
                         + ", ".join(map(str, stale)))
    print(f"{'Checked' if check_only else 'Built'} {len(targets)} figures"
          + ("" if check_only else f", updated {len(stale)}"))


if __name__ == "__main__":
    main()
