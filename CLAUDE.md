# CLAUDE.md

## AI policy (course text, verbatim: do not edit)

Allowed:
explaining concepts, papers, the handout and error messages;
reviewing and debugging code, but the student writes any fix to the core algorithm;
support code: reading inputs, printing output, test scripts, input generators, draw, and everything in experiments/;
slide wording, English and layout. The numbers, pictures and conclusions must come from their own runs.
Not allowed:
having AI write, complete or rewrite the core algorithm in run.py. Editor autocomplete must be off while working on that code;
sharing code, prompts or AI answers with another group doing the same option.
Required:
an AI_USE.md file at the top of the repository, listing the date, tool, what was asked and what was kept. In a pair, each student records their own use, and “no AI used” is a valid entry;
in the interview, being able to explain and change any line in the repository.
Integrity: breaking these rules, or leaving AI use out of AI_USE.md, goes under the university’s academic integrity policy.

### How Claude applies it
- **Core algorithm = off limits.** Never write, complete or rewrite it in `run.py`: building and updating gains, picking the next cell, the balance check during a pass, the pass itself, the best-prefix rollback, and the multi-pass/multi-start loop. No snippets and no line-by-line pseudocode either. When reviewing or debugging, point to the line and explain the problem; the student writes the fix.
- **Support code** (parsing, printing, test scripts, input generators, `draw`, `experiments/`) only when asked. If it's unclear whether something is core or support, ask first.
- **Slides:** wording, English and layout only. Never invent numbers, plots, pictures or conclusions.
- Never publish or share code, prompts or answers. No Artifacts, docs or other external services for project content.
- Keep everything simple enough that the student can explain and change any line in the interview.
- At the end of each session, add a draft row to the log in `AI_USE.md` (date, tool, what was asked). The student fills in "What was kept".

### OPEN: the handout's integrity rule is stricter
The handout (Rules for every option → Integrity) says: *"You may use a language model only to explain a Python error message, or one sentence of an assigned paper. It may not see this handout, any benchmark file or your source code."* That conflicts with the "Allowed" list above.
**Until the student confirms with the instructor which rule applies:** don't open anything in `tests/` (benchmarks) or any source code without the student's explicit go-ahead in that session.
Exposure so far: Claude has read the handout (.md), `START_HERE.txt` and `docs/CSCE3304_Slide_Outlines.pdf` (2026-11-25). On 2026-11-27, with the student's go-ahead, it read `run.py` (empty at the time) and the public tests, and wrote the support code in `run.py`. It has not read `grade.py`.

## Project: Hypergraph partitioner, Fiduccia–Mattheyses (CSCE 3304 Project 2, Option 3, individual, grader `fm`)

Bipartition netlists of up to a few hundred cells with FM on **hyperedges**. A net with more than 2 cells stays one hyperedge and is never split into graph edges; a graph min-cut does not count.

### Dates (Fall 2026)
| When | What |
|---|---|
| **Thu Nov 26, 23:59** | Intermediate checkpoint: core cases pass, plus repository and commits |
| **Sat Dec 5, 23:59** | Final: code, `draw`, `slides.pdf` (20–30 slides), `presentation.pdf`. Commits after this are not graded |
| Sun Dec 6 / Wed Dec 9 | 10-minute presentation (about 8 minutes of talk and 2 of questions), with demo results |
| After the presentations | ~15-minute solo interview: walk through the code, make a small change live, answer questions on the slides and the alternatives |

### Repository requirements
- Private GitHub repo with instructor `shalan` as a collaborator.
- `run.py` at the top level.
- Commits spread over the three weeks, each message saying what changed. No commits of your own by the checkpoint scores 0 there.
- Status on 2026-11-25: this folder is **not a git repo yet** and has **no `run.py`**.

### Weights (share of the project; the project is 15% of the course)
Checkpoint 10 · core cases at the final 10 · full cases 30 · `draw` 10 · full deck 5 · presentation 10 · GitHub history 10 · interview 15.
Each automatic item is split equally among its cases. The grader prints a score out of 50 (core 10, full 30, draw 10).

### Program rules
- Python 3.10+, **standard library only** in `run.py` (`experiments/` may use anything, cited). No external tools may be called from `run.py`.
- Run as `python3 run.py COMMAND ARGS...` from the repo root. Results go to stdout. **120 s limit** per run.
- Input: whitespace-separated tokens, and `#` starts a comment that runs to the end of the line.
- "Sorted" means Python `sorted()` on the strings.
- Never hard-code answers for the public files; hidden cases are also run.

### Model (spec)
- A net is **cut** if it has cells on both sides. Cut = number of cut nets.
- Balance with n cells: each side holds between `floor(0.4n)` and `ceil(0.6n)` cells.
- **Gain** of a cell = (+1 for each of its nets where it is the last cell on its side) − (1 for each of its nets that lies entirely on its side).
- **One pass:**
  - All cells start unlocked.
  - Repeatedly move the unlocked cell with the highest gain among the moves that keep the balance, then lock it. Break gain ties by **cell name, ascending**. A move that would break the balance is not taken.
  - The pass ends when no unlocked cell can legally move.
  - Then keep the prefix of moves (possibly empty) with the **smallest cut**. On a tie, keep the **shortest** prefix.

### I/O
Input:
```
.cells c1 c2 ...
.net NAME c1 c2 ...
.init c1 c2 ...      # PART0 at the start (core cases only); every other cell is PART1
```
Output (names on each line sorted; k must equal the true cut of the printed partition):
```
CUT k
PART0 a b ...
PART1 c d ...
```
Commands:
```
python3 run.py pass FILE              # one pass from .init (core cases)
python3 run.py part FILE              # full partitioner, ignores .init (full cases)
python3 run.py draw FILE PARTITION    # SVG of a partition file in the output format above
```

### Test cases
- **Core** (`pass`, exact text match): `pass1`, `pass2`. PART0 is the side that started as the `.init` cells.
- **Full** (`part`): public `part12` (12 cells) and `part40` (40 cells, nets of up to 5 pins). Hidden: a 16-cell netlist, a 55-cell netlist whose natural split breaks the balance, and a 200-cell netlist with nets of up to 6 pins.
  - The result must be balanced, and the cut may exceed the reference by at most `max(1, floor(0.15 × ref))`.
  - Cell names say nothing about the structure.
  - A single pass from an arbitrary start misses the bound, so run passes until the cut stops improving, from several starts.
- **Draw:** checked on one public and one hidden netlist.
- **Grading:** exact match ignores trailing spaces and trailing blank lines, nothing else. An unbalanced partition, or a CUT line that doesn't match the partition, fails the case (an illegal result scores 0).

### `draw` requirements
- Well-formed SVG written as text (`<svg> <rect> <line> <circle> <polyline> <text>`).
- The two sides as separate regions.
- Every cell as `<text>` with its exact name.
- Every net drawn, for example as a star from a centre point to its cells.
- Cut nets stand out.
- The cut and both side sizes in the title, plus a legend and readable labels.

### Non-goals (never in `run.py`; allowed in `experiments/`)
k-way or recursive partitioning; multilevel (hMETIS-style) coarsening; weighted cells or nets; terminal propagation or placement; other netlist formats.

### Report items (in `slides.pdf`, all on `part40.txt`)
1. Cut after every move of one pass, with the kept prefix marked.
2. Cut after each pass of one run, until it stops improving.
3. At least 10 random balanced starts: best, median and worst cut, and the run time.
4. The partition found with each net replaced by graph edges between all its cells: count its cut nets, compare with the hypergraph cut, and explain the difference.
5. Time per pass on a self-made netlist of at least 1,000 cells: how the highest-gain cell is found (gain buckets?) and how that cost scales.

### Alternatives study
- Read at least **3** published approaches, with full citations and an explanation of how each works.
- Implement and run at least **2** alternatives in `experiments/`, with `experiments/README.md` saying how to run each.
- Compare cut and run time against netlist size (public cases plus larger generated ones), as a table or plot. Say why the winner wins and where it loses.
- Suggested: KL on the clique-expanded graph; spectral bisection (Fiedler vector, power iteration); simulated annealing; multilevel/hMETIS; KaHyPar or hMETIS on converted inputs; gain buckets vs. a plain scan; many random starts vs. one.
- Reading: Kernighan & Lin, Bell System Technical Journal, 1970 (the problem). Fiduccia & Mattheyses, "A linear-time heuristic for improving network partitions", DAC 1982 (the code).

### Slides (suggested outline, from `docs/CSCE3304_Slide_Outlines.pdf`)
- **Full deck (~25 slides), in order:**
  - Title.
  - Why partitioning matters.
  - The problem and formats.
  - Nets vs. cliques.
  - FM in one picture (`draw` of `pass1` or `part12`).
  - Data structures.
  - Initial gains and gain updates.
  - Choosing the next cell.
  - One pass and the best prefix.
  - Passes and starts.
  - Complexity.
  - Reports 1–5.
  - Results against the bound.
  - Reading.
  - The two alternatives.
  - Comparison.
  - Why the winner wins.
  - Conclusions.
  - References.
- **Presentation (~9 slides, 10 min):**
  - Problem: 1 min.
  - FM: 3 min.
  - Demo on `part40.txt`: 3 min. A live `run.py` run, the `draw` picture, the cut against the bound, the cut-per-move plot, and best/median/worst over 10 starts.
  - One alternative: 1 min.
  - Questions: 2 min.
- Slide titles state the point; plots get labelled axes with units and name their input file; run times say which machine.

### Files here
- `CSCE3304_Project_Option3_fm.md`: the handout, with figures embedded as base64. `docs/` holds the PDF copy and the slide outlines.
- `START_HERE.txt`: the package overview.
- `grade.py`: the grader, public cases only. `tests/manifest.json`, `tests/fm/visible/`, `tests/fm/expected/`: the public cases.
- `figures/fm_gains.{svg,png}`: the handout's figure of `pass1` gains.
- `AI_USE.md`: the required AI log.

Check commands:
```
python3 grade.py fm --sub /path/to/repo --only core   # exactly what the checkpoint runs
python3 grade.py fm --sub /path/to/repo               # the full submission
```
