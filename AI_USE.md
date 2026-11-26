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
