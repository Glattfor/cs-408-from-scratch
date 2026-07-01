<p align="center">
  <strong>CS 408 From Scratch</strong>
</p>

<p align="center">
  Build the four pillars of computer science — data structures, computer organization, operating systems, and computer networks — from raw intuition first.
</p>

---

> **408 is the Chinese graduate entrance exam in computer science.** Most prep material is lecture notes and past papers. This curriculum is different: every concept is implemented by hand before a textbook answer is shown, so the abstractions stop being magic.

## What this is

- A self-contained curriculum structured like `ai-engineering-from-scratch` (phases → lessons → code → tests → quizzes).
- **Phase 1: Data Structures** is the deep-dive pilot — all 12 lessons are implemented end-to-end.
- Phases 2–6 provide the scaffold and resource map; lessons are added incrementally.
- Each lesson ships runnable code, unit tests, a 6-question quiz, and links to legal external resources.
- No copyrighted videos or textbooks are hosted here. Only official URLs are recorded in `external/index.md`.

## Phases

| Phase | Title | Status |
|-------|-------|--------|
| 00 | Setup & 408 Overview | ✅ complete |
| 01 | Data Structures | ✅ complete (12 lessons) |
| 02 | Computer Organization | ✅ complete (9 lessons) |
| 03 | Operating Systems | 📋 planned |
| 04 | Computer Networks | 📋 planned |
| 05 | From-Scratch Labs | 📋 planned |
| 06 | Exam Prep & Integration | 📋 planned |

## The shape of a lesson

```text
phases/<NN>-<phase>/<NN>-<lesson>/
├── docs/
│   └── en.md          # lesson explainer
├── code/
│   ├── main.py        # runnable implementation
│   └── tests/
│       └── test_main.py
├── quiz.json          # 6 questions: 1 pre + 3 check + 2 post
└── outputs/           # reusable artifact (skill, prompt, cheat-sheet)
```

## Getting started

```bash
cd phases/01-data-structures/01-arrays-and-linked-lists/code
python3 main.py
python3 -m unittest discover tests -v
```

## External resources

See `external/index.md` for official course links, video playlists, and cloned reference repositories.

## License

MIT — see [LICENSE](LICENSE).
