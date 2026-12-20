# Writing Guide

## Purpose

Write durable, understandable technical knowledge rather than a collection of disconnected definitions.

## Recommended structure

1. **Problem and motivation:** Describe a concrete need.
2. **A single running example:** Keep input values and assumptions consistent.
3. **Observation:** Show what happens before naming the concept.
4. **Derivation:** Introduce notation, equations, and reasoning step by step.
5. **Interactive experiment:** Allow a parameter to change and explain its effect.
6. **Limitations:** State assumptions, edge cases, and failure modes.
7. **Connections:** Link prerequisite and related chapters.
8. **References:** Cite primary documentation, textbooks, or papers.

## Authoring conventions

- Write all public content in English.
- Use `.qmd` for Quarto pages.
- Use `$...$` for inline mathematics and `$$...$$` for display equations.
- For cross-referenced equations, use `$$ ... $$ {#eq-example}` and refer to `@eq-example`.
- Keep JavaScript experiments deterministic and browser-side when hosting on GitHub Pages.
- Add a new page to `website.sidebar.contents` in `_quarto.yml`.
- Distinguish explanations, code examples, assumptions, and numerical approximations.
- Do not copy copyrighted articles or technical books into the library.

## Example metadata

```yaml
---
title: "Concept Name"
description: "A concise statement of the problem addressed."
---
```

## Mathematical formalisation in computer-science lessons

**Global editorial requirement:** Use mathematical notation whenever it improves precision or abstraction. For every JVM and Microservices lesson, conclude with a **Mathematical Abstraction** section. Apply the same principle to future computer-science, algorithm and system-design chapters as appropriate.

1. Begin with one concrete running example; derive an abstraction from its actual states, actions, constraints or dependencies.
2. Define every symbol, domain, unit and condition that readers need to interpret the relation.
3. Prefer sets, functions, relations, transition systems, invariants, graphs, inequalities and equations according to what the concept really expresses.
4. Distinguish **normative guarantees**, **definitions**, **idealised models**, **approximations**, **heuristics** and **measured observations**. Do not present the last three as specification theorems.
5. Write LaTeX in Quarto using inline `$...$` and display `$$...$$`. Introduce notation in the body where it helps; close the lesson with a concise mathematical synthesis.
6. Explain the formal relation in clear English, map it back to the same code or example, and state limits or assumptions.
7. Do not add ornamental formulae just to make a page look academic. Where no useful formalisation exists, explain the limitation instead of inventing false precision.

### Good examples

- **JMM:** `hb = (po ∪ sw)⁺` expresses ordering (with correct symbol definitions).
- **JVM GC:** live objects form the root-reachable set of a reference graph.
- **Microservices:** model dependencies as a directed graph; model deadlines as inequalities and circuit breakers as state transitions.
- **Queues:** use Little's law only under appropriate assumptions, and distinguish it from a deterministic queue-growth approximation.

### Required closing section

Use `## Mathematical Abstraction`, include a display formula or formal relation when justified, and explain the symbols and assumptions immediately below it.

## AI & Mathematics curriculum writing standards

- Keep chapter sequencing and source-section citations traceable to *Mathematics for Machine Learning* (Deisenroth, Faisal and Ong, 2020), without copying the book's prose, illustrations, examples or exercises.
- Use the original six-order delivery dataset across foundational and applied lessons, extending it only where necessary.
- Every lesson needs a **real problem**, mathematically stated relationship, **worked calculation**, interpretation, assumptions or failure cases, and a question that can be solved without memorising a definition.
- Distinguish an **exact theorem** from a fitted estimate or simplified pedagogical model; label illustrative algorithms that do not implement full numerical optimisation.
- Prefer Python standard-library examples that run with a single file; do not silently require optional packages or incompatible library versions.
- Do not copy book PDFs into this public repository. Link to https://mml-book.com/ for authorised reading.

## Advanced system-design interview chapters

- The intellectual difficulty must come from **formal guarantees, failure schedules, counterexamples and trade-offs**, not from unnecessary infrastructure.
- Each interview problem includes a question, an explicit naive design, a violating sequence, mathematics, original small TypeScript/NestJS code, production limitations and difficult follow-ups.
- Distinguish a **single-process proof** from cross-replica correctness; document where atomic database writes, leases, fencing, durable queues or broker semantics become necessary.
- Link to public Meta/Google/Microsoft research and interview-practice resources as *inspiration*, without claiming a specific company asked a private or verbatim question.
- Keep pure algorithms separately executable and test edge cases: duplicates, unknown outcomes, out-of-order events, version reversals, expired leases, and starvation.
- Use stable current language/framework releases; verify with official documentation and CI before claiming a successful build.

## Non-negotiable mathematical teaching requirement

**For every mathematics or algorithm formula anywhere in a chapter:** immediately after the displayed formula, provide (1) a **symbol-by-symbol explanation** including domain, units and indexing conventions; and then (2) **a real numerical substitution** showing each step. The reader must be able to reproduce the calculation. Repeat this for every later formula, not only the first one. Avoid ornamental formulas that add no explanatory value.

### Standard for Algorithms chapters

The model lesson is [`algorithms/hash-table/`](algorithms/hash-table/index.qmd). `algorithms/check-depth.test.mjs` enforces the structure, and `algorithms/check-labs.test.mjs` runs every lab.

**Teach like a patient teacher of a ten-year-old, then go all the way to interview level.** Simple first, advanced last, and never skip a step in between.

Sections, in this order and with these exact headings:

1. `## The problem`: one tiny concrete problem with real values, plus why the obvious method is too slow or wrong.
2. `## Explain it like I'm ten`: a `::: {.callout-tip}` analogy (lockers, queues of children, a maze). Cite well-known teachers where they fit: CLRS, Sedgewick and Wayne (Java), Knuth, Skiena, Bentley, Erickson, Bhargava. Verify every attribution.
3. `## From simple to advanced`: `### Level 1`, `### Level 2`, and so on. Each level adds one idea: the idea, then its math with numbers, then short Java. Cover the real variants of the topic, not only the textbook one. A hash table must cover every collision strategy (linked-list chains, red-black-tree bins as in `java.util.HashMap`, linear, quadratic and double-hash probing, Robin Hood, cuckoo). Backtracking must write out the state-space tree, its node count, the pruning condition and the recurrence.
4. `## Why it works and what it costs`: an invariant or induction proof in plain words, and costs derived by counting operations on the example.
5. `## Common mistakes`: a table of mistake, symptom and fix.
6. `## Interview problems`: two to four problems, ordered by difficulty, at least one LeetCode **(Hard)**. The exception is a tag with no Hard problem on LeetCode (Shell, Concurrency, Reservoir Sampling, Rejection Sampling), which ends with the hardest problem available. Each is `### N. LeetCode <id>: <title> (<difficulty>)` with **Problem.**, **Math first.** (the model as a formula, symbols defined, numbers from the example substituted), **Idea.**, the Java solution, and **Answer.** (the traced result and the complexity).
7. `## Mathematical Abstraction`: the core of the topic in one or two display formulas, with symbols and one numeric example.
8. `## References`: CLRS 4th edition chapter, Sedgewick and Wayne or other sources used, and LeetCode problem links.

**Math.** After every display formula, within a few lines, write a list starting "where" that defines each symbol in plain words. Then give an "Example:" that substitutes the lesson's own numbers step by step to a final value. Do this for every formula. A display equation that is itself the substitution needs no second explanation.

**Code (Java).**
- **The lab file.** Each topic has one lab file, `algorithms/<slug>/<Name>Lab.java`. It is a single file that runs with `java <Name>Lab.java`, builds with only the JDK, and compiles on Java 21 and later without preview features.
- **The lab checks itself.** Its `main` checks every number the lesson quotes, plus edge cases, and prints `OK`.
- **Lesson code comes from the lab.** Every ```java block in the lesson must be an exact excerpt of the lab. A block whose first line is `// sketch` is exempt; use that only for deliberately wrong code.
- **Short and plain.** Keep code and examples concise and easy to understand: one idea per block, usually 5–20 lines, the plainest correct version, with optimisations described in prose. Never pile code up.
- **Other languages where they fit.** The Database topic uses SQL, with a lab `database_lab.py` that runs the queries in Python's built-in `sqlite3`. The Shell topic uses Bash, with a lab `shell_lab.sh`. Each prints `OK`.

**Honesty.**
- Cite CLRS 4th edition chapters where the concept is covered. Do not pretend that LeetCode tags such as Shell or Sliding Window are textbook chapters.
- Write all explanations, code and examples independently. Use LeetCode discussions only for insight and pitfalls.

**A page consisting of generic definitions, one unexplained formula, a prompt to study, or no actual worked example is not a complete lesson.**

### Standard for Programming Languages chapters

Applies to Go, Python, JavaScript, TypeScript, C# and Prolog (Java and Rust keep their own structure). The model chapter is [`programming-languages/go/10-channels.qmd`](programming-languages/go/10-channels.qmd). `programming-languages/check-languages.test.mjs` holds the chapter list, enforces this standard and runs every lab; `ONLY=go/10-channels` narrows it to some chapters.

**Each language is a folder.** `programming-languages/<language>/index.qmd` introduces the language and links every chapter; chapters are `NN-<slug>.qmd`; labs live in `<language>/labs/`.

**Teach the language's core concepts, like a patient teacher of a ten-year-old, then go all the way to interview level.** A chapter is about what the language guarantees and how it works underneath, not a syntax tour.

Sections, in this order and with these exact headings:

1. `## The problem`: a concrete problem with real values that this concept solves, and what goes wrong without it.
2. `## Explain it like I'm ten`: a `::: {.callout-tip}` analogy. Cite the language's designers and well-known teachers where they fit, and verify every attribution and quote.
3. `## From simple to advanced`: `### Level 1`, `### Level 2`, at least three levels. Each level adds one idea: the idea, its math where it fits with numbers, then short code from the lab and its result.
4. `## How it works underneath`: the runtime or compiler mechanism (data structures, the scheduler, the event loop, the type checker's rule), checked against the official source.
5. `## Common mistakes`: a table of mistake, symptom (the exact error message where there is one) and fix.
6. `## Interview questions`: at least three `### N. <question>` entries, each with an **Answer.** that is precise and, where useful, backed by lab code.
7. `## Summary`: the core idea in one display formula, then a short bullet list of rules.
8. `## References`: official documentation and specifications first, then the books, talks and articles used, with working links.

**Math.** Every chapter states its core idea in at least one display formula. After every display formula, within a few lines, write a list starting "where" that defines each symbol in plain words, then an "Example" that substitutes the chapter's own values step by step. Use only what both KaTeX and MathJax render.

**Code.**

- **One lab per chapter**, which checks every result the chapter quotes and prints `OK` last.

  | Language | Lab | Run, from `labs/` |
  |---|---|---|
  | Go 1.27 | `<slug>/main.go` (one module, `labs/go.mod`) | `go run -race ./<slug>`, plus `go vet ./...` |
  | Python 3.14 | `<slug>.py` | `python3 -I <slug>.py` |
  | JavaScript (Node 26) | `<slug>.mjs` | `node <slug>.mjs` |
  | TypeScript 7 | `<slug>.ts` | `npx tsc -p .` (strict, erasable syntax only), then `node <slug>.ts` |
  | C# 14 (.NET 10) | `<slug>.cs` | `dotnet run --no-cache <slug>.cs` (`labs/global.json` pins the .NET 10 SDK, because a file-based app targets whichever SDK runs it; `labs/Directory.Build.props` turns off Native AOT) |
  | SWI-Prolog 10 (CI also runs Ubuntu's 9.2) | `<slug>.pl` | `swipl -q -g main -t halt <slug>.pl`; never assert exact `statistics(inferences)` counts, which change between releases |

- **Lesson code comes from the lab.** Every code block tagged with the language (`go`, `python`, `js`, `ts`, `csharp`, `prolog`) must be an exact excerpt of the chapter's lab, compared line by line after trimming. A block whose first line is a `sketch` comment (`// sketch`, `# sketch`, `% sketch`) is exempt; use it only for code that cannot run in the lab, such as a compile error, a deadlock, or trimmed runtime source. Program output and REPL or Prolog query transcripts go in `text` blocks; commands go in `bash` blocks.
- **Prove compile-time claims.** TypeScript labs use `// @ts-expect-error` for every type error the chapter shows, so `tsc` fails if the error ever disappears.
- **No warnings.** A lab that prints a compiler or runtime warning fails.
- **Short and plain.** One idea per block, usually 5–20 lines, the plainest correct version. Never pile code up.

## Finance lessons — beginner clarity without sacrificing rigour

Use the three supplied references as the basis:
- David G. Luenberger, *Investment Science*, 2nd ed. (2014); 1st ed. (1998) for cross-checking historical structure.
- Frank J. Fabozzi (ed.), *The Handbook of Fixed Income Securities*, 8th ed. (2012).

Do not reproduce copyrighted textbook paragraphs, tables, exercises or images. Attribute the specific chapter and write a **new** miniature example. Avoid treating historical market-specific convention details as automatically current.

Each finance page must contain a **dated cash-flow story**, one important concept, an exact formula, the meaning of every symbol, a substitution with actual numerical values immediately afterwards, an explanation of **why** the equation is valid, and an explicit list of assumptions/conditions that break the shortcut.

Prefer extending the same bond (face 100, annual coupon 5, two years remaining) rather than inventing an unrelated bond for every section. For advanced concepts such as duration, convexity, spot/forward rates, bootstrapping, default/recovery, portfolio covariance, CAPM and option pricing, never erase the derivation just because it seems difficult. Translate the math into ordinary language, then back into a tiny Python demonstration. All interest rates in code are **decimals**, so 5% is 0.05 and 1bp is 0.0001.

The Finance lab must stay dependency-free and must pass its numeric tests before publication. Explicitly distinguish market prices from contractual payments, yield from realised return, and risk-neutral parameters from observed historical probabilities.

### Standard for Fixed Income chapters: illustrated stories

Applies to every page in `finance/fixed-income/` and `finance/fixed-income/formula-stories/`. The model chapter is [`formula-stories/01-continuous-compounding.qmd`](finance/fixed-income/formula-stories/01-continuous-compounding.qmd). `finance/check_curriculum.py` enforces the structure, the figures and the labs.

**Write a picture book that ends at desk level.** A primary- or lower-secondary-school reader must be able to follow the story; a professional must find the exact formula, its conventions and its limits.

**The cast of Maple Town** (drawn once in [`illustrations/cast.svg`](finance/fixed-income/illustrations/cast.svg)):

| Character or place | Role in the stories |
|---|---|
| Mia | Runs the Acorn Bond Fund; does the numbers |
| Leo | Her ten-year-old brother; asks the naive question that opens the idea |
| Grandpa Ben | Retired bond trader; explains with analogies |
| Town Hall | The government borrower; its yields form the **Town Hall curve** (a treasury curve) |
| Sunny Bakery | A company borrower; pays a credit spread |
| River Bank | The banks; their rates form the **bank curve** (an interbank/swap curve) |
| Currency booth | Where home dollars become euros or yen |

**Running example.** The Town Hall bond: face 100, annual coupon 5, two years left. The Town Hall curve quotes 4% for one year and 5% for two years (annual compounding), which are continuous rates $\ln 1.04=3.9221\%$ and $\ln 1.05=4.8790\%$. Extend this example before inventing a new one.

**Sections, in this order:**

1. A `callout-note` titled **In one line**: the formula and what it is for.
2. `## The story`: a scene with the cast and real numbers, and the first figure.
3. `## Explain it like I'm ten`: a `callout-tip` analogy. Cite a real person only when the attribution is verified.
4. `## The formula, one piece at a time`: `### Step 1`, `### Step 2`, and so on. After every display formula write **What the symbols mean:** and then **Put in the numbers:**. Put substitutions inline or in a table, not in a bare display formula.
5. `## Check it with the lab`: excerpts of the chapter's lab and its output.
6. A `## Why …` section that explains why the formula holds.
7. `## Where people slip`: a table of mistake, what goes wrong, and fix; then the model's limits.
8. `## Memory card`: three to five bullets.
9. `## References`: the Luenberger or Fabozzi chapter, then other public primary sources.

**Figures.** At least two per chapter, and three where the idea has three moves. Each is an SVG in the chapter's `images/` folder, shown as `![Scene k. caption](images/name.svg){fig-alt="…"}`, with a `fig-alt` that states the numbers.

- A figure tells part of the story: the cast does something, and the reader can follow it without the text.
- Each figure has a `Scene k · title` header, numbered orange badges with notes, and the chapter's own numbers written on the labels.
- Use a cream card (`#fffdf7`, rounded, `viewBox` 800 wide) so the figure stays readable in the dark theme, and the font `'Segoe UI', Helvetica, Arial, sans-serif`.
- Colours: ink `#1f2937`, muted `#6b7280`, teal `#167b72` (Mia, results), orange `#d97706` (annotations), blue `#2563eb` (Town Hall curve), green `#16a34a` (cash in), red `#dc2626` (losses, limits), gold `#fbbf24` (coins).
- Draw the cast with `<use href="#mia" …/>`. Put `<!-- cast:start -->` and `<!-- cast:end -->` inside `<defs>`, then run `python3 finance/fixed-income/illustrations/build_figures.py <files>` to copy in the symbols. An `<img>` cannot load another file, so each SVG must contain its own copies.
- An axis that does not start at zero says so on the picture.

**Labs.** Each Formula Stories chapter has `formula-stories/labs/<chapter>.py`. The lab uses only the standard library, writes rates as decimals, asserts every number the chapter quotes, and prints `OK`. Every `python` block in the chapter is an exact excerpt of its lab. The original fixed-income chapters keep using `finance/examples/finance_lab.py`.

**Sources.** Formula Stories teach standard, publicly documented fixed-income mathematics (Hull; Fabozzi; Luenberger; the RiskMetrics Technical Document; Black, 1976; Garman and Kohlhagen, 1983; Hagan and West, 2006; public index and issuer rules) in original words and numbers. Never name a real firm, vendor or proprietary system, and never copy proprietary parameters such as calibrated constants or lookup tables. Use clearly made-up illustrative values instead.


## Mathematics and Mathematical Puzzles

The mathematics category is separate from AI & Mathematics (which serves machine learning). The second-level Mathematics category is **Mathematical Puzzles**, grounded in Anany and Maria Levitin's *Algorithmic Puzzles* (Oxford University Press, 2011).

Preserve the source's difficulty distinctions and puzzle numbers, but paraphrase its puzzles and create original explanations, diagrams, examples and proofs. Do not reproduce copyrighted page text, solution prose, hint text or book figures. Do not create hundreds of empty topic pages: publish only fully written lessons.

A puzzle lesson must include:
1. A simple real-world interpretation and an explicit goal;
2. One or more small numerical cases before any unfamiliar notation;
3. A mathematical formula or invariant appropriate for the puzzle;
4. The meaning of **every** symbol, immediately under its displayed formula;
5. Substitution with actual values, immediately after the notation explanation;
6. A solution derivation and proof, including an optimality/lower-bound argument if the puzzle asks for a minimum;
7. A generalisation and the assumptions under which it remains valid;
8. A genuinely useful independent exercise, plus a book puzzle/page reference.

Keep program code separate and optional. The purpose is to learn abstract mathematics and reasoning **without requiring programming**. When a checker or script is added, require deterministic tests and distinguish example verification from a general proof.


## Mathematics / Bayes' Theorem course: one illustrated story world

Applies to every lesson in `mathematics/bayes-theorem/`. The model lesson is [`01-basic-probability.qmd`](mathematics/bayes-theorem/01-basic-probability.qmd). Run `python3 mathematics/puddleton/build_figures.py --check` before publishing.

**One town, one cast, every level.** All pictures happen in Puddleton, a small rainy town. The cast is drawn once in [`mathematics/puddleton/cast.svg`](mathematics/puddleton/cast.svg), shared with the linear algebra course, and is never redrawn or restyled inside a figure. Do not invent a new setting, a new art style or a new character for a single picture: put the scenario in the hands of someone from the cast instead.

| Character or place | Role in the pictures |
|---|---|
| John | Walks to work in the rain under his red umbrella (wet, dry, damaged umbrella); has an old boiler (cold water, faults, his complaint); catches a made-up virus (fever, headache, dry cough) |
| Ada | John's sister, the engineer. Runs the workshop machines A, B and C (defective devices) and the web shop's three servers and database; does the sums in her notebook |
| Kit | Ada's ten-year-old daughter. Plays with the bag of balls, the boxes, dice and coins; asks the naive question |
| Dr Rosa | Runs Puddleton Clinic; her tests and patients use hypothetical teaching numbers, labelled as made-up |

**Keep the lesson's numbers.** A figure shows the numbers the text already uses. When a scenario recurs (the boiler, the umbrella, the virus, the three servers), its numbers stay the same from level to level.

**Figures.** Each lesson shows at least three scenes as `![Scene k. caption](images/NN-slug-name.svg){fig-alt="…"}`: at least two in the teaching sections and one that sets up the exercises.

- Let the picture carry the idea, so a reader understands it without reading the lesson: the cast acts it out, a speech bubble states the insight in plain words, quantities are counted with icons or written as picture equations (three red balls over five balls), arrows show the flow, and the result is large. Keep the text inside a figure short.
- An exercise scene shows the given numbers and marks each asked quantity with an orange `?`. It never shows an answer.
- Follow the Fixed Income figure rules: a cream card (`#fffdf7`, `viewBox` 800 wide), the header `Scene k · title`, a muted tag at the top right (`Level n · Puddleton`, or `Level n · exercises`), numbered orange badges, labels carrying the lesson's numbers, and a `<title>` and `<desc>` that state the numbers.
- Colours: ink `#1f2937`, muted `#6b7280`; red `#dc2626` for the hypothesis being tested (red ball, infected, defective, faulty, overloaded) and blue `#2563eb` for its alternative; teal `#167b72` for Ada and results; orange `#d97706` for badges and questions; green `#16a34a` for evidence that is kept; grey for outcomes the evidence rules out. Three numbered hypotheses (boxes, servers) are blue, orange and `#0d9488`, as in the Level 8 interactive lab; boiler states are normal blue, degraded orange, failed red.
- Draw the cast with `<use href="#john" …/>`. Leave `<!-- cast:start -->` and `<!-- cast:end -->` inside `<defs>`, then run `python3 mathematics/puddleton/build_figures.py <files>` to copy in the symbols. A new recurring prop goes into `cast.svg`, not into one figure.

## Computing Foundations: Operating Systems, Compilers, Quantum Computing

This top-level category includes three requested second-level subjects: Operating System Principles, Compiler Principles, and Quantum Computing. Quantum computing is interdisciplinary, **not literally a subfield of classical operating-system engineering**; keep the conceptual distinction explicit.

Use current primary sources from Linux kernel documentation, LLVM's official tutorial and IBM Quantum Learning. Avoid version-specific claims unless dated and supported.

Every chapter requires a real motivating problem, exactly one principal mathematical expression, an immediate explanation of **every symbol**, numerical substitution with worked arithmetic, an explanation of why the relationship holds, and a limitation or counterexample. Explain like teaching a child without deleting the mathematical derivation.

Prefer a 10-line minimal example to a complicated framework. Python examples are independent numerical checks, not OS kernels, compiler toolchains or quantum-hardware simulators. The curriculum and examples must pass automated checks. Do not create placeholder pages.


## Mathematics / Linear Algebra Fundamentals: the Puddleton picture course

Applies to every lesson in `mathematics/linear-algebra/`. The source is the uploaded *No Bullshit Guide to Linear Algebra*, second edition, by Ivan Savov. **The supplied PDF is a 152-page extended preview of a 596-page book.** Follow its order and ideas; write every explanation, example, figure and exercise yourself. Never copy the book's prose, figures, exercises or solutions, and never commit the PDF.

**Same town, same people as the Bayes course.** Linear algebra happens in Puddleton too, drawn from the shared cast in [`mathematics/puddleton/cast.svg`](mathematics/puddleton/cast.svg). Run `python3 mathematics/puddleton/build_figures.py --check` before publishing.

| Who | Linear algebra role |
|---|---|
| **Kit** (10) | Draws arrows on her tablet, hunts treasure on the Puddleton map, asks the naive question |
| **Ada** | The engineer: her wall screen shows Kit's tablet through a projector; her matrix machine turns one vector into another |
| **John** | Buys buns, cookies and muffins at the Bakery; logs his old boiler; tests sunglasses (polarizers) |
| **Dr Rosa** | Places orders, keeps clinic records, checks the probability vectors |

**Numbers that come back.** Reuse these so each level adds a new view of a story the reader already knows.

| Thread | Fixed facts |
|---|---|
| Puddleton map | $x$ = blocks east, $y$ = blocks north. Home $H=(0,0)$, Treasure $(3,2)$, Bakery $(4,1)$, Workshop $(1,3)$, Clinic $(-2,2)$. Kit's moves: skip $\mathbf s=(1,1)$, step $\mathbf e=(1,0)$, so Treasure $=2\mathbf s+\mathbf e$ |
| Tablet → wall | Ada's screen in normal mode is $A=\begin{bmatrix}2&1\\1&-1\end{bmatrix}$: $T(1,0)=(2,1)$, $T(0,1)=(1,-1)$, Kit's swipe $(3,2)\mapsto(8,1)$, $\det A=-3$, $A^{-1}=\tfrac13\begin{bmatrix}1&1\\1&-2\end{bmatrix}$ |
| Stretch mode | $S=\begin{bmatrix}2&1\\1&2\end{bmatrix}$: eigenvalue 3 along $(1,1)$, eigenvalue 1 along $(1,-1)$ |
| Quarter-turn mode | $R=\begin{bmatrix}0&-1\\1&0\end{bmatrix}$ turns every arrow 90° anticlockwise: $R(3,2)=(-2,3)$ |
| Bakery | bun $b=£2$, cookie $c=£1$, muffin $m=£3$. John: $2b+3c=7$; Ada: $b+c=3$. With muffins: John $2b+3c+m=10$, Ada $b+c+m=6$, Kit $c+m=4$ (one answer). Rosa's $b+2m=8$ is true but equals $3\times$Ada $-$ John, so John, Ada and Rosa alone leave the prices undetermined (Level 4) |
| Weather | rain stays rain 0.8, rain → sun 0.2, sun → rain 0.5, sun stays sun 0.5; long-run share of rainy days $5/7$ |

**Lesson shape.** Each level page follows this order:

1. `## Learning objective`: the one question of the level, asked in the story.
2. Two to four numbered idea sections (`## 1. …`). Each one gives the story moment, its Scene, one displayed formula, then **Every symbol explained:**, **Substitute real numbers:** and why the formula holds. Say what can go wrong.
3. `## Guided practice`: two examples worked step by step.
4. `## Exercises`: at least twelve numbered problems. Under `### Warm-up`, plain computations. Under `### Puddleton exercises`, an exercise set-up Scene and then story problems.
5. `## Worked solutions and explanations`: one entry per exercise, with the same number. Each entry gives the answer, the steps, and a one-line check or reason, so a reader who got it wrong can see where.
6. `**Bridge to Level n+1:**`, then `**Book link:**` with the matching sections of Savov's book, then the navigation line.

**Figures.** These are the same rules as the Bayes course. Use a cream card `#fffdf7` with border `#e7dcc4`, an 800-wide viewBox and a 20px bold header "Scene k · …" at (24,36). Put a muted tag "Level n · Puddleton" (or "Level n · exercises") at the top right. Use `'Segoe UI', Helvetica, Arial, sans-serif`, orange `#d97706` numbered badges, and at least three captioned Scenes per level. Exercise Scenes show only the givens, with orange "?" marks. Captions and `fig-alt` say what the picture shows, and a picture should explain itself with little text.

| Colour | Means |
|---|---|
| blue `#2563eb` (`arrow-blue`) | first input vector, $x$-direction, $\mathbf e_1$ |
| orange `#d97706` (`arrow-orange`) | second input vector, $y$-direction, $\mathbf e_2$ |
| teal `#167b72` (`arrow-teal`) | result: a sum, an output, an image on the wall |
| green `#16a34a` (`arrow-green`) | a special direction kept by the map: eigenvector, projection, best fit |
| red `#dc2626` (`arrow-red`) | wrong, forbidden or not linear |
| grid `#e5e7eb`, axes `#9ca3af`, ink `#1f2937`, muted `#6b7280` | coordinate planes and text |

Tests and checks verify arithmetic; they do not replace a proof.


## Interviews (future book-based section)

Interviews is a separate top-level Knowledge Library category. Its content is intentionally **source-led**. Only the landing page and the editorial guide exist until the user uploads interview-preparation books. Do not claim any future source has been read or generate numerous empty topic pages.

When an interview source is uploaded, inspect its actual chapters, terminology and examples before designing second-level categories. Build rigorous, independently worded learning chapters with small examples, symbol definitions and numerical substitutions, concise interview explanations and follow-up challenges. Attribute sources, distinguish source material from illustrative extensions, and avoid copyrighted prose or illustrations. Preserve the user's established English-language teaching style; prefer British English for spoken interview answers.


## Interviews → Tips & Notes → Algorithm Mathematical Techniques

This third-level topic contains **reusable mathematical mini-proofs**, not copied solutions and not a second entire algorithms textbook. Search credible public resources before adding content: CP-Algorithms, USACO Guide and LeetCode problem discussions; distinguish formal proofs from community heuristic advice.

Each chapter must contain an interview recognition trigger, an exact displayed formula or invariant, **definitions of every symbol immediately after the display**, a substituted small numeric example, the correctness argument, a counterexample or limitation, a 20-second memory card and a link to a relevant public source. Include a representative problem to practice, but do not reproduce copyrighted solution text.

The key design criterion is **memorisation value**: after reading a chapter, the user should be able to derive the algorithmic idea, not just recite one implementation. Avoid piling code, many variants and unrelated formulas onto one page. A compact one-page memory sheet complements 30 fully worked lessons.

Run the curriculum audit and dependency-free Python numerical checks before publishing. Distinguish an empirical passing test from a general proof.


## Correction: Numerical Mathematics in Interview Tips & Notes

**Numerical & Algebraic Tricks** is the primary mathematical memorisation resource. It is explicitly about relationships between **numbers**: differences of squares, expansions of powers, summation identities, divisibility, modular arithmetic, inequalities, square roots, rounding, bit-level numerical identities and binomial coefficients.

Do NOT fill the section with algorithm-design patterns like DFS, BFS, dynamic programming, sliding window or monotone stack. Those are preserved separately in the **Algorithm Reasoning Patterns** section.

Every numerical identity lesson must display a correct formula, define every symbol IMMEDIATELY under it, substitute actual numbers, derive/prove the identity, give an algorithm-relevant number example, warn about assumptions such as sign, integer domains or overflow, and provide a new exercise. Use concise, independently written mathematics rather than a big code example.

If a coding lab checks example values, tests are supplementary; derive the identity algebraically for the general case.
