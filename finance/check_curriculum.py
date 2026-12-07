#!/usr/bin/env python3
"""Check depth, maths explanations and navigation for all 42 finance lessons.

Each main formula must immediately explain symbols and substitute numbers.
Fixed-income chapters are told as illustrated stories: each needs a story
section and at least two annotated SVG figures. Formula Stories chapters also
need their own lab that prints OK, and their Python blocks must be copied from it.

Numerical correctness of the shared lab is tested in examples/test_finance_lab.py.

    python3 finance/check_curriculum.py                       # everything
    ONLY=01-continuous-compounding python3 finance/check_curriculum.py
"""
from pathlib import Path
import os
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
STORIES = "fixed-income/formula-stories"
GROUPS = {
    "foundations": [
        "01-cash-flow-timeline", "02-compounding-and-present-value",
        "03-npv-and-irr", "04-no-arbitrage", "05-total-return-vs-yield"
    ],
    "fixed-income": [
        "bond-pricing", "02-yield-and-total-return",
        "03-clean-dirty-and-accrued", "04-spot-rates-and-discount-factors",
        "05-curve-bootstrapping", "06-forward-rates", "duration",
        "07-convexity", "08-dv01-and-key-rate-risk",
        "09-immunization-and-liability-matching",
        "10-credit-spreads-default-recovery", "11-callable-mbs-and-oas",
        "12-carry-and-roll-down", "13-floating-rate-notes"
    ],
    STORIES: [
        "01-continuous-compounding", "02-forwards-par-rates-and-flat-forwards",
        "03-bootstrapping-from-bond-prices", "04-two-curves-and-one-spread",
        "05-bump-and-reprice", "06-key-rate-tents",
        "07-floaters-and-inflation-linkers", "08-sinkers-callables-and-mbs",
        "09-bond-futures-and-fx-forwards", "10-options-on-bonds-and-currencies",
        "11-fund-exposure-and-look-through", "12-factor-exposures-and-returns",
        "13-ewma-volatility-and-currency-triangles",
        "14-total-risk-tracking-error-and-var"
    ],
    "portfolio": [
        "01-return-variance-diversification",
        "02-markowitz-and-efficient-frontier", "03-capm-and-beta",
        "04-tracking-error-attribution", "05-var-expected-shortfall-stress"
    ],
    "derivatives": [
        "01-forwards-and-futures", "02-interest-rate-swaps",
        "03-binomial-option-pricing",
        "04-delta-hedging-and-replication"
    ]
}
STORY_GROUPS = {"fixed-income", STORIES}
FIGURE = re.compile(r"!\[[^\]]+\]\((images/[\w-]+\.svg)\)\{[^}]*fig-alt=\"[^\"]{40,}\"")
MIN_FIGURES = 2
MIN_LABELS = 6


def assert_math_explained(page: Path, content: str) -> None:
    tokens = list(re.finditer(r"\$\$", content))
    assert len(tokens) >= 2 and len(tokens) % 2 == 0, (
        f"Missing/unpaired display formula: {page}"
    )
    for i in range(0, len(tokens), 2):
        tail = content[tokens[i + 1].end(): tokens[i + 1].end() + 2000]
        # Quarto may attach a {#eq-...} label to a closing display delimiter.
        tail = re.sub(r"^\s*\{#eq-[^}]+\}", "", tail).lstrip()
        near = tail[:380].lower()
        assert re.search(r"symbol|means|notation|explain", near), (
            f"Formula has no immediate symbol explanation: {page}"
        )
        after = tail[:1750].lower()
        assert re.search(
            r"substitut|actual numbers|concrete numbers|numbers|calculate|"
            r"put.*number|real numbers|real value|numerical",
            after,
        ), f"Formula has no worked numerical substitution: {page}"


def assert_illustrated_story(page: Path, text: str) -> list[Path]:
    """A fixed-income chapter is a story with labelled pictures."""
    assert "\n## The story\n" in text, f"No '## The story' section: {page}"
    assert "\n## Explain it like I'm ten\n" in text, f"No ten-year-old analogy: {page}"
    figures = FIGURE.findall(text)
    assert len(figures) >= MIN_FIGURES, (
        f"Needs {MIN_FIGURES}+ SVG figures with a captioned fig-alt: {page}"
    )
    for figure in figures:
        svg_path = page.parent / figure
        assert svg_path.is_file(), f"Missing figure {svg_path}"
        svg = svg_path.read_text()
        assert "<title" in svg and "<desc" in svg, f"Figure needs <title> and <desc>: {svg_path}"
        labels = len(re.findall(r"<text\b", svg))
        assert labels >= MIN_LABELS, (
            f"Figure needs {MIN_LABELS}+ text labels, has {labels}: {svg_path}"
        )
    return [page.parent / figure for figure in figures]


def assert_lab_matches(page: Path, text: str) -> None:
    """The chapter's lab runs, prints OK, and supplies every Python block."""
    lab = page.parent / "labs" / (page.stem + ".py")
    assert lab.is_file(), f"Missing lab {lab}"
    run = subprocess.run([sys.executable, "-I", lab.name], cwd=lab.parent,
                         capture_output=True, text=True, timeout=120)
    lines = run.stdout.strip().splitlines()
    assert run.returncode == 0 and lines and lines[-1] == "OK", (
        f"Lab failed: {lab}\n{run.stdout}{run.stderr}"
    )
    lab_lines = [line.rstrip() for line in lab.read_text().splitlines()]
    for block in re.findall(r"```python\n(.*?)```", text, re.S):
        wanted = [line.rstrip() for line in block.strip("\n").splitlines()]
        found = any(lab_lines[i:i + len(wanted)] == wanted
                    for i in range(len(lab_lines) - len(wanted) + 1))
        assert found, f"Python block is not an exact excerpt of {lab.name}: {page}"


def check_chapter(group: str, chapter: str) -> list[Path]:
    """Check one lesson and return the figures it shows."""
    page = ROOT / group / (chapter + ".qmd")
    assert page.is_file(), f"Missing chapter {page}"
    text = page.read_text()
    assert len(text) > 1400, f"Chapter too thin: {page} ({len(text)})"
    assert "Luenberger" in text or "Fabozzi" in text, f"Missing textbook basis: {page}"
    assert_math_explained(page, text)
    figures = []
    if group in STORY_GROUPS:
        figures = assert_illustrated_story(page, text)
    if group == STORIES:
        assert_lab_matches(page, text)
    return figures


def check_navigation(yml: str) -> None:
    for group, chapters in GROUPS.items():
        overview = (ROOT / group / "index.qmd").read_text()
        for chapter in chapters:
            assert chapter + ".qmd" in overview, (
                f"Not listed in group overview: {group}/{chapter}"
            )
            assert f"finance/{group}/{chapter}.qmd" in yml, (
                f"Not listed in site navigation: {group}/{chapter}"
            )


def check_figures_built(figures: list[Path]) -> None:
    """Every figure must already contain the cast it uses (self-contained SVG)."""
    builder = ROOT / "fixed-income/illustrations/build_figures.py"
    run = subprocess.run([sys.executable, "-I", str(builder), "--check",
                          *map(str, figures)], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr


def main() -> None:
    only = {name for name in os.environ.get("ONLY", "").split(",") if name}
    total = 0
    figures = []
    for group, chapters in GROUPS.items():
        for chapter in chapters:
            if only and chapter not in only:
                continue
            figures += check_chapter(group, chapter)
            total += 1
    if figures:
        check_figures_built(figures)
    if only:
        print(f"PASS: {total} selected finance lessons.")
        return
    assert total == 42, f"Unexpected total: {total}"
    yml = (REPO / "_quarto.yml").read_text()
    check_navigation(yml)
    source_guide = (ROOT / "guides/books-and-learning-map.qmd").read_text()
    assert "Luenberger" in source_guide and "Fabozzi" in source_guide
    for path in [
        "finance/index.qmd",
        "finance/guides/books-and-learning-map.qmd",
        "finance/examples/index.qmd",
    ]:
        assert (REPO / path).is_file(), f"Missing finance reference page {path}"
    assert "finance/examples/finance_lab.py" in yml, "Python source not published"
    print(f"PASS: {total} complete finance lessons; equations, examples and navigation.")
    print("PASS: illustrated fixed-income stories, labelled figures and self-checking labs.")


if __name__ == "__main__":
    main()
