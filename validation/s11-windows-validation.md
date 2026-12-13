# Sprint 11 — Windows validation evidence

Date: 2026-12-13.
Evidence: user-provided Windows CMD transcript, not an independently executed CI run. The user previously reported remote HEAD `8326110b3db293cf6f82fa8993602bc608fb0db3`; the tested local checkout SHA and working-tree cleanliness were not separately reported.

## Commands and observed output

```text
python -m unittest discover -s scripts -v
Ran 29 tests in 0.029s
OK

python scripts/validate_repository.py
{'references': 83, 'grammar': 18, 'vocabulary': 15, 'schemas': 2}
```

All five new adaptive/schema test methods passed, along with the existing 24 regression and integration methods. The validator completed successfully. No failures were reported. This validates the implemented checks, not pedagogical effectiveness, official exam accuracy, textbook access, or production rendering. Adaptive weights remain uncalibrated heuristics. No private learner records included.
