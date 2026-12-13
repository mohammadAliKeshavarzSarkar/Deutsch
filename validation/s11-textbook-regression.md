# Sprint 11 — Windows regression evidence

Date: 2026-12-13. User supplied PowerShell execution output from their local Deutsch checkout.

- python -m unittest discover -s scripts -v: 44 tests, 0.023 seconds, OK.
- python scripts/validate_repository.py: references 85, grammar 18, vocabulary 15, schemas 2.
- Includes real-catalogue advisory-only test, variable duration and skip tests, activation and scoring gates.
- Remote tree observed during evidence recording: b22703a63111f7b174cab2dde0d97d89ea14bf9c; 46 test methods found by static inspection. Local commit SHA and working-tree cleanliness were not supplied, so exact revision equivalence is not established.

This is user-reported actual execution, not an assistant-run test. Passing tests do not establish textbook edition, authorization, answer-key accuracy, learner proficiency, or release readiness.

## Revision reconciliation

User subsequently supplied local HEAD b22703a63111f7b174cab2dde0d97d89ea14bf9c, matching the observed remote revision. git status --short showed only untracked scripts/__pycache__/. No tracked modifications reported. Static method count is not equivalent to unittest discovery; 44 executed tests remain the authoritative count.
