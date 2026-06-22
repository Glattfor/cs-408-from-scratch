# AGENTS.md

Operating manual for contributors and AI agents touching this repo.

The repo is a curriculum, not a SaaS app. The lessons are the product.

---

## Philosophy

408 covers four foundational areas of computer science: data structures, computer organization, operating systems, and computer networks. Every concept is introduced through a concrete problem, implemented from scratch in code, validated with tests, and connected back to the exam context. Frameworks and black boxes are introduced only after the underlying mechanism is understood.

---

## Repo layout

```text
phases/
  NN-phase-slug/
    NN-lesson-slug/
      docs/en.md              # lesson explainer
      code/                   # implementation + tests
      quiz.json               # 6 questions
      outputs/                # reusable artifact (skill / prompt / cheat-sheet)
README.md                     # public face
ROADMAP.md                    # phase/lesson status
glossary/terms.md             # canonical term definitions
external/
  index.md                    # official URLs and cloned reference repos
  clones/                     # git clones of selected open-source repos
scripts/                      # automation
site/
  build.js                    # parses README + ROADMAP + glossary -> data.js
```

---

## Hard rules

1. **One commit per lesson directory.** Never batch multiple lessons into one commit.
2. **Conventional commit subjects** ≤72 chars: `feat(phase-NN/MM): <slug>`.
3. **Mermaid or SVG only** for diagrams. No ASCII / Unicode box-drawing.
4. **Every fenced code block needs a language tag.** Use `text`, `json`, `python`, `c`, `bash`, `console`, `mermaid`, `yaml` as appropriate.
5. **Original implementations only.** Don't copy paste from exam prep notes; write the code and explanations yourself.
6. **Stdlib-first.** Python lessons should run with the standard library unless a lesson specifically needs NumPy or another allowed dependency.
7. **Never commit generated files.**
8. **No copyrighted materials.** Do not download or host textbooks, lecture recordings, or exam papers. Link to official sources only.

---

## Allowed dependencies

| Language   | Allowed                              |
|------------|--------------------------------------|
| Python     | stdlib only (NumPy allowed for CO lessons when explicitly needed) |
| C          | standard C library                   |

---

## Lesson contract

### docs/en.md frontmatter

```markdown
# <Title>

> <One-line hook>

**Type:** <Learn | Build | Reference>
**Languages:** <comma-list matching the main.* files in code/>
**Prerequisites:** <comma-list of upstream lessons, or "None">
**Time:** ~<estimate in minutes>

## Learning Objectives
- <4-6 bullet points starting with a verb>
```

### quiz.json schema

```json
{
  "lesson": "<dir-slug>",
  "title": "<Lesson Title>",
  "questions": [
    {"stage": "pre",   "question": "...", "options": ["a","b","c","d"], "correct": 0, "explanation": ""},
    {"stage": "check", "question": "...", "options": ["a","b","c","d"], "correct": 1, "explanation": ""},
    {"stage": "check", "question": "...", "options": ["a","b","c","d"], "correct": 2, "explanation": ""},
    {"stage": "check", "question": "...", "options": ["a","b","c","d"], "correct": 1, "explanation": ""},
    {"stage": "post",  "question": "...", "options": ["a","b","c","d"], "correct": 3, "explanation": ""},
    {"stage": "post",  "question": "...", "options": ["a","b","c","d"], "correct": 0, "explanation": ""}
  ]
}
```

Exactly 6 questions: 1 pre + 3 check + 2 post. `correct` is zero-indexed.

### code/

- Runs end-to-end and exits 0 on the canonical command for the language.
- Self-terminating demo. No infinite stdin loops.
- 4-6 line header comment citing the lesson's `docs/en.md` path.

### code/tests/

- 5+ unit tests minimum.
- Python tests run with `python3 -m unittest discover tests -v`.

---

## Per-PR validation

Run locally before pushing:

```bash
python3 scripts/audit_lessons.py
python3 scripts/check_readme_counts.py
```

For each lesson touched:

```bash
cd phases/NN-phase/MM-lesson/code
python3 main.py && python3 -m unittest discover tests -v
```

---

## External resources

All external resources (videos, courses, reference repos) are documented in `external/index.md`. Only clone open-source repositories with clear licenses. Do not download copyrighted videos or textbooks.

---

Last reviewed: 2026-06-22.
