# S12 — Brain v0 regression

Date: 2026-12-13. Tested code revision: `1888b657122dc8795caa5977330fc013caf17cee`.

GitHub Actions [run 49144524468](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49144524468): Ubuntu job 151176951839, 107/107 tests in 0.040 s; Windows job 151176952129, 107/107 tests in 0.073 s. Both jobs completed successfully. Both validators reported references 86, grammar 18, vocabulary 15, schemas 2, vocabulary_packages 42. Logs inspected.

Eight brain tests cover skill paths, input routing, unavailable versus empty memory, unreviewed evidence, performance-only snapshots, source gates, tutor handoff, integrated allocation and invalid requests. This establishes a deterministic routing baseline, not natural-language intent accuracy, source retrieval quality, autonomous tutoring or persistent memory. The optional evidence maps and completeness flags are trusted caller inputs. No actual learner records or copyrighted source contents are stored.

Architecture and roadmap documentation added after tested code revision. Subsequent CI run 49144586342 was still in progress at the last observation (Ubuntu completed successfully with 107 tests; Windows not yet complete). S12 v0 code validation complete at the tested revision; integration with S13/S14 and AI-level evaluation remain open. No MAK or existing ChatGPT automation changes.
