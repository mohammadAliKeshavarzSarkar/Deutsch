# Sprint 11 — Cross-platform CI regression

Date: 2026-12-13. Tested commit: `5746a638ee587a477382bddbca65fb71826bb435`.

Evidence: GitHub Actions run [49143917462](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49143917462), both jobs completed successfully. Job logs inspected.

| Runner | Python | Tests | Time | Validator |
| --- | --- | ---: | ---: | --- |
| ubuntu-latest (151175027633) | 3.12.16 | 99/99 | 0.036 s | passed |
| windows-latest (151175028048) | 3.12.10 | 99/99 | 0.069 s | passed |

Both logs reported references 86, grammar 18, vocabulary 15, schemas 2, vocabulary_packages 42. The workflow pins jsonschema 4.23.0, but not transitive dependencies, runner images or action commit SHAs. Both jobs emitted a Node.js 20 deprecation warning for checkout@v4 and setup-python@v5 (runner forced Node.js 24); this is a maintenance issue, not a failed test. Update and verify action versions in a subsequent CI maintenance change.

Direct clone from the assistant's container was blocked by DNS resolution; execution took place in GitHub Actions instead. This is the first independently retrieved cross-platform 99-test baseline. It supersedes the user-reported 72-test baseline, not the educational acceptance requirements. No real learner outcomes, official TDN scores, textbook authorization, audio playback or Anki import were demonstrated by this run.
