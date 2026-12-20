#!/usr/bin/env python3
"""Audit the fourteen-level Puddleton linear algebra course.

Each level must keep the lesson shape described in WRITING_GUIDE.md: explained
formulas with numbers substituted, guided practice, at least MIN_EXERCISES
exercises and one worked solution for every exercise, with matching numbers.
The figures are checked separately by mathematics/puddleton/build_figures.py.
"""
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MIN_EXERCISES = 13
LEVELS = [
    "01-equations-and-functions", "02-vectors", "03-matrices-and-linearity",
    "04-row-reduction", "05-products-determinants-inverses",
    "06-lines-planes-projections", "07-span-basis-dimension",
    "08-linear-transformations", "09-change-of-basis-invertibility",
    "10-eigenvalues-eigenvectors", "11-orthogonality-decompositions",
    "12-applications", "13-markov-chains-pagerank", "14-quantum-mechanics",
]
SECTIONS = ["## Learning objective", "## Guided practice", "## Exercises", "### Warm-up",
            "### Puddleton exercises", "## Worked solutions and explanations", "**Book link:**"]
NUMBERED = re.compile(r"^(\d+)\. ", re.M)


class CurriculumError(Exception):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CurriculumError(message)


def check_level(number: int, stem: str, nav: str, home: str) -> int:
    """Check one lesson and return its exercise count."""
    path = HERE / f"{stem}.qmd"
    require(path.is_file(), f"missing lesson {path.name}")
    text = path.read_text()
    require(f'title: "Level {number} — ' in text, f"{stem}: title must start 'Level {number} — '")
    for heading in SECTIONS:
        require(heading in text, f"{stem}: missing {heading}")
    require(text.count("**Every symbol explained:**") >= 2, f"{stem}: explain the symbols of each formula")
    require(text.count("**Substitute real numbers:**") >= 2, f"{stem}: substitute numbers into each formula")
    require("Savov" in text.split("**Book link:**")[1], f"{stem}: the book link must name Savov")

    exercises_part = text.split("## Exercises")[1].split("## Worked solutions and explanations")[0]
    solutions_part = text.split("## Worked solutions and explanations")[1]
    exercises = [int(n) for n in NUMBERED.findall(exercises_part)]
    solutions = [int(n) for n in NUMBERED.findall(solutions_part)]
    require(exercises == list(range(1, len(exercises) + 1)), f"{stem}: exercises must be numbered 1, 2, 3, ...")
    require(len(exercises) >= MIN_EXERCISES, f"{stem}: {len(exercises)} exercises, need {MIN_EXERCISES}+")
    require(solutions == exercises, f"{stem}: worked solutions {solutions} do not match exercises {exercises}")

    require(f"mathematics/linear-algebra/{stem}.qmd" in nav, f"{stem}: not in _quarto.yml")
    require(f"]({stem}.qmd)" in home, f"{stem}: not linked from the course home")
    if number < len(LEVELS):
        require(f"]({LEVELS[number]}.qmd)" in text, f"{stem}: no link to the next level")
    return len(exercises)


def main() -> None:
    nav = (ROOT / "_quarto.yml").read_text()
    home = (HERE / "index.qmd").read_text()
    require('section: "Linear Algebra Fundamentals"' in nav, "_quarto.yml: missing the course section")
    require("linear-algebra/index.qmd" in (ROOT / "mathematics/index.qmd").read_text(),
            "mathematics/index.qmd: missing the course link")
    reading_map = (HERE / "reading-map.qmd").read_text()
    require("152-page" in reading_map and "596-page" in reading_map,
            "reading-map.qmd: say the source is a 152-page preview of a 596-page book")
    counts = [check_level(n, stem, nav, home) for n, stem in enumerate(LEVELS, start=1)]
    print(f"PASS: {len(LEVELS)} levels, {sum(counts)} exercises, each with a worked solution")


if __name__ == "__main__":
    try:
        main()
    except CurriculumError as error:
        raise SystemExit(f"FAIL: {error}")
