# AI_USE.md

Source of truth: the course AI policy in `CLAUDE.md`. Breaking these rules, or leaving AI use out of the log below, falls under the university's academic integrity policy.

## Rules for the AI assistant

### Never
- Write, complete or rewrite the **core algorithm in `run.py`**. This includes "small" fixes, pseudocode that maps line by line to the code, and pasted snippets.
- Make up numbers, plots, pictures or conclusions for slides. These come only from the student's own runs.
- Share or publish code, prompts or AI answers anywhere another group could see them.

### Allowed
- Explaining concepts, papers, the handout and error messages.
- Reviewing and debugging any code, **including `run.py`**: point to the line, say what is wrong and why, and suggest what to look at. The student writes the fix to the core algorithm.
- Writing support code: reading input, printing output, test scripts, input generators, `draw`, and anything in `experiments/`.
- Slides: wording, English and layout only.

### Always
- If it is unclear whether some code is core algorithm or support code, **ask before writing it**.
- Keep support code simple enough that the student can explain and change every line in the interview.
- At the end of each session, add a draft row to the log below. The student checks it and fills in "What was kept".

## Student reminders
- Turn editor autocomplete off while working on the core algorithm in `run.py`.
- In a pair, each student records their own use. "No AI used" is a valid entry.

## Log

| Date | Student | Tool | What was asked | What was kept |
|------|---------|------|----------------|---------------|
| 2026-11-25 | | Claude Code (Claude Opus 5.5) | Turn the AI policy in `CLAUDE.md` into this file: rules for the AI plus the required log | |
| 2026-11-25 | | Claude Code (Claude Opus 5.5) | Read the project requirements and summarise them in `CLAUDE.md`. The AI saw the handout (.md), `START_HERE.txt` and the slide-outlines PDF. It did not see benchmark files, `grade.py` or any code, and wrote no code. | |
| 2026-11-26 | | Claude Code (Claude Opus 5.5) | Run `git init`, create the private GitHub repo, commit and push. Git commands only, no code. | |
| 2026-11-26 | | Claude Code (Claude Opus 5.5) | Explain from the handout what `run.py` must contain and how to check it. Explanation only, no code. | |
| 2026-11-27 | | Claude Code (Claude Opus 5.5) | Explain from the handout what the intermediate checkpoint requires. Re-read the checkpoint sections of the handout and `START_HERE.txt`; checked git log/remote. Did not open `run.py`, `tests/` or `grade.py`. Explanation only, no code. | |
| 2026-11-27 | | Claude Code (Claude Opus 5.5) | With the student's go-ahead, read `run.py` (empty) and the public tests (`tests/manifest.json`, `pass1/2` inputs and outputs, `part12.json`, the top of `part40.txt`). Wrote the support code in `run.py`: `parse`, `cut_size`, `print_result`, `main` (command dispatch), and an empty `fm_pass` stub (signature and docstring only). Did not write any of the pass. | |
| 2026-11-27 | | Claude Code (Claude Opus 5.5) | Explain what "core cases" means, correct my understanding of the partitioning goal, and say how much is due at the checkpoint. Explanation only, no code. | |
| 2026-11-27 | | Claude Code (Claude Opus 5.5) | Explain how the balance range depends on n. Explanation only, no code. | |
| 2026-11-27 | | Claude Code (Claude Opus 5.5) | Suggest where my code goes: which file, the order of functions in `run.py`, and what each one takes and returns. Function names and responsibilities only; no code or pseudocode for the pass. | |
| 2026-11-27 | | Claude Code (Claude Opus 5.5) | Ask whether `math` is allowed. Answer: yes, it is standard library. Review of my `balance_bounds`: pointed out the `NameError` at line 49 (`floor`/`ceil` used without `math.`); I write the fix. | |
| 2026-11-27 | | Claude Code (Claude Opus 5.5) | Ask whether the gain function should return one cell's gain or a snapshot of all gains. Explanation only (one-cell design, recompute each step for now, incremental updates later); no code. | |
| 2026-11-27 | | Claude Code (Claude Opus 5.5) | Review my functions in `run.py` and run the core grader (0/2: `fm_pass` not written, `NameError` at line 49 still there). Explain what FILE means in `run.py pass FILE`. Review only, no code. | |
| 2026-11-27 | | Claude Code (Claude Opus 5.5) | Rate my `fm_pass`/`gains`/`cell_nets`/`balance_bounds` and run the core grader (0/2: CUT 7/9). Traced the cut after each move with a throwaway debug script (not in the repo): the move order is right, but the best-prefix rollback is missing. Also flagged that ties are broken by file order, not by name. Review only; I write the fixes. | |
| 2026-11-27 | | Claude Code (Claude Opus 5.5) | Re-check my `fm_pass` after I added the best-prefix rollback and the name tie-break, and run the core grader (2/2). Asked whether to commit and push. Review only, no code. | |
| 2026-12-05 | | Claude Code (Claude Opus 5.5) | Ask what is left for the final submission. Checked git log, file list and the end of `AI_USE.md`. Did not open `run.py`, `tests/` or `grade.py`. Plan only, no code. | |
| 2026-12-05 | | Claude Code (Claude Opus 5.5) | Write the `draw` command (support code) and show it in chat, not in the file. With my go-ahead, read `run.py` once for context (no edits). Claude tested `draw` on a made-up netlist in its scratch folder (not a benchmark). I choose what to paste into `run.py`. | |
| 2026-12-05 | | Claude Code (Claude Opus 5.5) | Audit `run.py` and say how to test it. Read `run.py` (no edits), ran the full grader (40/50: `draw` fails with `NameError: escape`), and timed `part` on random netlists Claude generated in its scratch folder (not in the repo). Also ran `fm_full` on `part40.txt` with 10 seeds (did not view the file). Review only; I write any fixes. | |
| 2026-12-05 | | Claude Code (Claude Opus 5.5) | Split my uncommitted work into step commits (fm_pass comments, part, draw, AI log), each graded before committing, all dated today. Then the experiments (allowed support code): Claude installed mtkahypar + matplotlib in `experiments/.venv`, opened `tests/fm/visible/` with my go-ahead, and wrote `experiments/gen.py`, `kl_clique.py`, `kahypar_run.py`, `reports.py`, `compare.py` and `README.md`. Claude ran them only to test them and deleted its outputs; the numbers in my slides come from my own runs. | |
| 2026-12-05 | | Claude Code (Claude Opus 5.5) + Canva (via Claude) | Commit and push everything; build both slide decks in Canva. I told Claude to use Canva, which overrides my own "no external services" note in CLAUDE.md. Claude reran reports 1–5 with their fixed seeds to capture the printed text of my results, drew part12/part40 with my run.py draw, uploaded my plots and drawings to my Canva account, and generated the decks from an outline. Wording and layout by Claude/Canva; every number and plot is from my runs; the Mt-KaHyPar-at-scale conclusion is mine. | |
| 2026-12-05 | | Claude Code (Claude Opus 5.5) + Canva (via Claude) | Follow-up on the decks. Canva's generator redrew my plots as its own charts on the talk deck; Claude deleted those and inserted my real PNGs, and fixed a title typo. Canva failed to build the 25-slide deck (one error, then titles only), so Claude wrote `slides/slides.html` (layout and wording, my numbers and plots in `slides/img/`) and printed it to `slides.pdf` with Chrome. | |
| 2026-12-05 | | Claude Code (Claude Opus 5.5) | Model the problem for a quantum annealer. I proposed cut + a β balance term preferring 50/50; Claude pointed out my first formula was linear (it would put every cell in one side) and suggested a wall (slack bits) plus a small β bowl. Claude wrote `experiments/quantum_anneal.py` (dimod + local simulated annealer, no quantum hardware), checked the model by brute force, and tuned the helper strength. Claude's test runs: part12 cut 2, part40 cut 5–10, 200+ cells fail; I rerun for my slides. | |
| 2026-12-05 | | Claude Code (Claude Opus 5.5) + Canva (via Claude) | Literature check on quantum annealing for partitioning (Li et al. 2026, Ushijima-Mwesigwa et al. 2021, Rønnow et al. 2014), then quantum slides from my own runs (`experiments/results/qa_*.txt`). Claude drew a tunnelling diagram (matplotlib, no words) and added 2 slides to `presentation.pdf` in Canva (the diagram + my line; results + verified claims) and 3 slides to `slides.pdf` (same two + proposed research), plus one conclusion line and 3 references. The one-liner and the "worth exploring" conclusion are mine. | |
