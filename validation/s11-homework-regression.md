# Sprint 11 — Homework integration regression

Date: 2026-12-13

Evidence: user-provided Windows PowerShell transcript. Fast-forward from `9e0be76` to `b0a30d8` on main. No independent execution by assistant.

- `python -m unittest discover -s scripts -v`: 72 tests, 0.052s, OK.
- All five homework bridge tests, three integrated plan tests and synthetic learning pilot test passed.
- `python scripts/validate_repository.py`: references 85, grammar 18, vocabulary 15, schemas 2, vocabulary_packages 42.
- `git status --short`: empty.

This supersedes the 63-test baseline. Technical regression success does not establish linguistic quality, real learner outcomes, official TestDaF scoring validity or textbook access authorization. Recurrence and allocation remain heuristic; complete private evidence snapshots are required. No private learner data recorded.
