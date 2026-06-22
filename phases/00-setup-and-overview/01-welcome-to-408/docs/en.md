# Welcome to CS 408

> CS 408 is the Chinese graduate entrance exam in computer science; this curriculum turns it into a build-it-yourself journey.

**Type:** Learn
**Languages:** Python
**Prerequisites:** None
**Time:** ~30 minutes

## Learning Objectives
- Explain what CS 408 covers and how it is typically examined.
- Navigate the phases and lessons in this repository.
- Build a personal study schedule using the provided template.
- Identify the legal external resources linked in `external/index.md`.

## What is CS 408?

CS 408 is the unified professional-course exam for most Chinese computer-science graduate programs. It tests four subjects:

1. **Data Structures** — linear structures, trees, graphs, sorting, and searching.
2. **Computer Organization** — number systems, digital logic, CPU, memory hierarchy, I/O.
3. **Operating Systems** — processes, threads, scheduling, synchronization, memory, files, I/O.
4. **Computer Networks** — OSI/TCP-IP models, link/network/transport/application layers.

The exam mixes multiple-choice questions with comprehensive problems. Rote memorization is not enough; the best preparation connects every fact to a concrete mental model.

## How this curriculum works

Each lesson follows the same shape:

```mermaid
flowchart LR
    P["PROBLEM<br/>why does this matter?"] --> C["CONCEPT<br/>intuition and diagrams"]
    C --> B["BUILD IT<br/>implement from scratch"]
    B --> U["USE IT<br/>connect to textbooks and exam style"]
    U --> S["SHIP IT<br/>cheat-sheet, prompt, or skill"]
```

- Read `docs/en.md` for the narrative.
- Run `code/main.py` to see the concept in action.
- Run `python3 -m unittest discover tests -v` to verify the implementation.
- Answer the six questions in `quiz.json`.
- Keep the artifact in `outputs/` for review.

## Suggested study order

```mermaid
flowchart LR
    DS["Phase 01<br/>Data Structures"] --> CO["Phase 02<br/>Computer Organization"]
    DS --> OS["Phase 03<br/>Operating Systems"]
    CO --> CN["Phase 04<br/>Computer Networks"]
    OS --> CN
    CN --> Labs["Phase 05<br/>From-Scratch Labs"]
    Labs --> Prep["Phase 06<br/>Exam Prep"]
```

Data structures is the natural starting point because it trains algorithmic thinking and appears in nearly every other subject.

## External resources

All videos, course pages, and reference repositories are indexed in `external/index.md`. No copyrighted materials are hosted in this repository.

## Building your schedule

The `code/main.py` program in this lesson generates a printable 24-week schedule. Edit the constants at the top of the file to match your start date and available hours.
