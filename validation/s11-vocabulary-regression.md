# Sprint 11 vocabulary regression evidence

User-reported Windows PowerShell execution after fast-forward from 2369c92 to 5961ca7.

- `python -m unittest discover -s scripts -v`: 51 tests passed, 0 failures, 0.045 seconds; all seven vocabulary retrieval tests passed.
- `python scripts/validate_repository.py`: references 85, grammar 18, vocabulary 15, schemas 2.
- `git status --short`: empty output.

Evidence is the user-supplied terminal transcript, not an independent assistant execution. Revision inferred from successful pull output; full HEAD not separately queried. This validates the tested software baseline, not textbook access, answer keys, learning efficacy or complete catalogue validation. Curriculum and retention integration remain pending.
