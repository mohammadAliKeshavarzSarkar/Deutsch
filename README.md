# Deutsch

**A German-first, evidence-driven adaptive learning framework for B2–C1 recovery, academic German and Digital TestDaF preparation.**

Master Plan v0.9 · S13 Advanced RAG (only active milestone) · Pre-release

Deutsch is an open-view repository of reusable educational guidance, structured knowledge, AI tutor instructions and Python planning utilities. It is designed to turn fragmented language study into a coherent learning cycle, not to replace teachers, licensed textbooks or official examination assessment.

## 1. Why this project exists

Completing a language course does not necessarily mean retaining its vocabulary, grammar or productive skills. Learners returning after a break may recognize advanced German but struggle to retrieve words, construct accurate sentences, understand authentic speech or produce academic arguments under time pressure. Repeating an entire textbook from the beginning can waste time; practicing only exam formats can leave underlying weaknesses unresolved.

Deutsch began from this practical problem: recovering previously studied B2–C1 material while preparing for demanding university-level German and the digital TestDaF. Its initial academic context is postgraduate computer science and artificial intelligence, but the framework is intended to be reusable across disciplines and learners.

The central question is: **What should a learner study next, why, using which reliable material, and how will we know whether the learning has lasted?**

## 2. Objectives and boundaries

- Recover and consolidate B2 knowledge, then develop functional C1 competence.
- Build durable academic vocabulary, grammatical accuracy, comprehension and spontaneous production.
- Develop reading, listening, writing and speaking together rather than treating grammar as an isolated subject.
- Prepare for all four digital TestDaF components, with TDN 5 in each as an aspirational target, not a promised outcome.
- Adapt study priorities to reviewed errors, delayed recall, task performance and available time.
- Use authorized textbooks, authentic German media and original exercises with traceable sources.
- Produce coherent lessons, homework, corrections, review activities and eventually validated printable/mobile materials.

This is not an official TestDaF product, a certified language assessment, an autonomous linguistic grader, a textbook redistribution service or a production-ready learning platform. No exam result is guaranteed. Personal exam dates, schedules, submissions and diagnostic records belong in private configuration, not this public repository.

## 3. Educational philosophy

German is the default teaching language. Simplify German, provide examples and scaffolding, and switch languages when the learner needs it. Prioritize accuracy over aesthetics, understanding over memorization alone, independent transfer over copied answers, and evidence over unsupported claims.

Each learning cycle should contain a clear objective, explanation, guided practice, independent production, correction, delayed review and a decision about the next session. A correct answer once is not proof of mastery. Distinguish recognition, recall and independent use; record uncertainty and recurring errors rather than inventing scores.

The six planning categories are vocabulary, grammar, writing, listening, reading and speaking. Vocabulary and grammar support all four exam competencies. Default weekly weights are 25%, 25%, 15%, 15%, 10% and 10% respectively; these are planning defaults, not proficiency scores. Reviewed evidence can change the allocation while preserving coverage.

## 4. How the system works

```mermaid
flowchart TD
 A[Private learner goals and availability] --> B[Diagnostics and reviewed evidence]
 B --> C[Adaptive curriculum and time budget]
 C --> D[Grammar, vocabulary and four-skill objectives]
 D --> E[Original tasks or verified textbook and media candidates]
 E --> F[Source and assignment verification]
 F --> G[Lesson and homework]
 G --> H[Learner submission and correction]
 H --> I[Independent transfer and delayed review]
 I --> B
```

The diagram describes the intended workflow. The Python utilities implement selected parts; a tutor or learner must orchestrate the rest. There is no automatic end-to-end service or persistent learner database.

### Knowledge layer

The repository includes 18 grammar modules, 15 vocabulary modules, a grammar prerequisite taxonomy, an error-to-topic map, CEFR guidance, internal TestDaF task descriptions, original practice prototypes and rubrics. The 23 internal task-type labels cover seven reading, seven listening, two writing and seven speaking formats. Internal rubrics and practice tasks are not official score conversions or validated mock examinations.

### Planning and retention

The curriculum enumerates study sessions from dates and weekday availability, distributes integer minute budgets, and adjusts weights using reviewed evidence. Retention uses a 1/3/7/14/28-day review sequence with study-day scheduling and safeguards against false mastery. S14 adds an optional encrypted local snapshot adapter with a caller-managed key, revision checks and encrypted backup/restore/delete; it is not automatically connected to the tutor UI. Anki export supports rights-aware TSV output; real import and learner pilots remain pending.

### Textbook retrieval and activation

The provisional Grammatik aktiv B2–C1 catalogue covers 88 chapters, 88 proposed homework selections and 114 chapter-to-module relationships. Retrieval ranks relevant chapters using reviewed topic evidence, respects the grammar budget and reserves the upper estimated duration. Editorial topic mappings and duration estimates are not measured proficiency or verified assignments.

Public catalogue entries remain provisional. Activation is session-local and requires explicit review of chapter, selection, edition, ISBN, page and authorized access. Scoring additionally requires reviewed answer-key evidence. These are metadata gates, not automatic authentication of ownership, content or answer correctness. A candidate is never automatically assigned merely because it appears in the catalogue.

### Media and exam practice

The intended media workflow uses authentic German podcasts, videos, university lectures and official TestDaF examples. Metadata candidates and original formative prototypes exist, but playback, transcript correspondence, timing and keys must be checked before exam-mode or scored use. Do not substitute text-only tasks for authentic listening and call them equivalent.

## 5. Resource strategy

| Resource | Intended role | Current status |
| --- | --- | --- |
| Grammatik aktiv B2–C1 | Grammar recovery and targeted homework | 88 provisional chapter selections; exact copy ISBN and key verification incomplete |
| Mit Erfolg zum digitalen TestDaF | Exam-format preparation | Catalogue/access planning; detailed mapping pending |
| Sicher! C1.1 | Integrated advanced language development | Edition reconciliation and detailed mapping pending |
| Uni Sicher Deutsch 3 | Academic vocabulary | Edition, rights and detailed mapping pending |
| Campus Deutsch series | Academic reading, writing, listening and presentation | Candidate resources; access and mapping pending |
| Official TestDaF examples | Format and assessment reference | Reference records exist; source audit and media validation remain necessary |
| Authentic podcasts and videos | Listening and academic discourse | Candidate metadata; playback and content verification pending |
| Lexical datasets and Anki | Vocabulary enrichment and retention | Candidate datasets and export utility; rights review/import pending |

See [textbook catalogue](textbooks/catalog.md), [access policy](textbooks/access.md), [grammar inspection register](textbooks/chapter-mappings/grammar-inspection.md), [media catalogue](resources/media/README.md), [lexicon sources](knowledge/lexicon/sources.md) and [research source catalogue](research/source-catalog.md).

Primary external references include the [official digital TestDaF format](https://www.testdaf.de/de/teilnehmende/der-digitale-testdaf/aufbau-des-digitalen-testdaf/), [assessment information](https://www.testdaf.de/de/teilnehmende/der-digitale-testdaf/auswertung-des-digitalen-testdaf/) and [Council of Europe CEFR Companion Volume](https://rm.coe.int/cefr-companion-volume-with-new-descriptors-2020/16809ea0d4). These are reference entry points, not a claim of fresh verification of every recorded detail.

## 6. Repository guide

| Path | Purpose |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Operating instructions for AI assistants |
| [ROADMAP.md](ROADMAP.md) | Master Plan and sprint progression |
| [skills/](skills/catalog.md) | 21 modular AI tutor and production instruction sets |
| [knowledge/](knowledge/grammar/modules.md) | Grammar, vocabulary, CEFR, exam, competence, retention and tutor knowledge |
| [curriculum/](curriculum/README.md) | Deadline-driven planning and study policy |
| [textbooks/](textbooks/chapter-mappings/README.md) | Bibliography, access rules, provisional mappings |
| [resources/media/](resources/media/README.md) | Official-demo and authentic-media candidates |
| [scripts/](scripts/validate_repository.py) | Python utilities and regression tests |
| [templates/](templates/lesson.md) | Lesson and assignment structures |
| [standards/](standards/educational-quality.md) | Educational quality and source integrity |
| [design/](design/materials.md) | Materials design and MAK/FRAME integration |
| [research/](research/source-catalog.md) | Research evidence and source records |
| [validation/](validation/acceptance.md) | Acceptance criteria and test evidence |

## 7. Getting started

Clone the repository and use Python 3 with the dependencies required by the scripts (the schema tests require jsonschema). No automatic skill installation is performed.

```bash
git clone https://github.com/mohammadAliKeshavarzSarkar/Deutsch.git
cd Deutsch
python -m pip install -r requirements.txt
python -m unittest discover -s scripts -v
python scripts/validate_repository.py
```

The dependency version is not yet pinned and a reproducible CI baseline is still pending. These commands validate software and repository structure, not language competence.

For an AI tutor, read this README, AGENTS.md, ROADMAP.md, the two standards documents and [deutsch-learning](skills/deutsch-learning/SKILL.md). Explicitly load the relevant skills from the catalogue. Ask the learner for private goals, availability and current evidence; conduct diagnostics when evidence is absent. Use original practice when textbook verification is incomplete. Never claim that loading a repository automatically installs skills or enables tools.

For developers, inspect the existing interfaces and tests before changing them. Keep generated caches, private records, licensed files and credentials outside version control.

### Minimal planning example

From the repository root:

```python
import sys
import json
from pathlib import Path
sys.path.insert(0, "scripts")
from curriculum import textbook_plan

catalogue = json.loads(Path(
    "textbooks/chapter-mappings/grammar-catalogue.json"
).read_text(encoding="utf-8"))

# Synthetic demonstration, not a real learner record.
plan = textbook_plan(
    480,
    {"grammar": {"reviewed": True, "recurring_errors": 3}},
    {"G07": {"reviewed": True, "overdue": 2}},
    catalogue,
)
print(plan)
```

The result contains the six-category allocation, provisional textbook candidates, reserved and remaining grammar minutes, and an empty textbook assignment list. Actual assignment activation is a separate reviewed step.

## 8. Development roadmap

**Current execution gate:** S13 Advanced RAG is the only active milestone. Do not advance S14–S18 until S13 technical, chunking, retrieval, provenance, integration and evaluation gates are satisfied and the user explicitly authorizes proceeding. Later-stage code and notes already present in this repository are not authorization to continue those milestones.

| Sprint | Purpose | State |
| --- | --- | --- |
| S01 | Foundation, architecture and MAK alignment | Foundation implemented |
| S02 | CEFR and Digital TestDaF knowledge | Foundation implemented; source re-audit pending |
| S03 | Textbook library and access | Partial; grammar catalogue advanced |
| S04 | Lexicon and vocabulary sources | Partial |
| S05 | Authentic audio/video and podcasts | Partial |
| S06 | Grammar taxonomy and teaching | Taxonomy implemented; lesson expansion pending |
| S07 | Retention and spaced repetition | Utilities implemented; real import/pilot pending |
| S08 | Homework, correction and error analysis | Workflow and gates implemented; learner pilot pending |
| S09 | Four exam competencies | Practice prototypes; authentic media/full mocks pending |
| S10 | Adaptive curriculum and material production | Planning implemented; rendered material pilots pending |
| S11 | Integration, validation and release | In progress |

The next priorities are edition confirmation, exact answer-key checks, remaining textbook mappings, source re-audit, authentic media validation, a complete learner pilot, PDF/PPTX rendering pilots, dependency/CI reproducibility and release documentation. Prioritize actual learning over engineering for its own sake.

## 9. Validation and current maturity

As of 2026-12-13, the learner reported running **44 tests successfully in 0.023 seconds** on Windows at commit `b22703a63111f7b174cab2dde0d97d89ea14bf9c`. The structural validator reported 85 references, 18 grammar modules, 15 vocabulary modules and two schemas. The exact local revision was subsequently confirmed; only an untracked Python cache was reported. See [regression evidence](validation/s11-textbook-regression.md).

This is a historical execution baseline, not a fresh test of every later commit. The static count of test methods differed from unittest discovery and remains unexplained. Source-audit records are not substitutes for inspecting actual sources; some prior audit claims require independent re-verification. No release or production-readiness claim is made.

Release acceptance requires reproducible tests, source and rights review, verified textbook and media examples, real learner correction and delayed review, rendered material inspection and documented limitations.

## 10. Design and relationship to MAK

Deutsch inherits selected quality and visual principles from [MAK University System](https://github.com/mohammadAliKeshavarzSarkar/MAK-University-System), while remaining a separate repository. FRAME uses Paper #F5F3EE, Ink #161616, Signal #E64B3C, Inter typography, structured grids and Lucide-first icons. Accuracy and readable hierarchy precede decoration. See [MAK integration](design/mak-integration.md) and [materials design](design/materials.md).

The relationship does not authorize changes to MAK, external automations or private accounts. PDF, mobile and slide output require their own rendering and quality checks.

## 11. Privacy, copyright and contributions

Public visibility is not a blanket license to redistribute third-party materials. Keep textbooks, answer-key reproductions, transcripts without redistribution rights, access codes, private links, credentials and learner records out of Git. Use references and original exercises rather than copying protected material. No repository-wide license has yet been established; do not assume unrestricted reuse.

Contributions should state the problem, educational rationale, sources, rights, changes, tests actually executed and remaining limitations. Separate observed evidence from estimates and proposals. Never invent citations, page numbers, ISBNs, audio content, test outcomes or learner scores. Follow [educational quality](standards/educational-quality.md) and [source integrity](standards/source-integrity.md).

For handoff, start with the README and roadmap, inspect the latest commits and validation records, identify unresolved blockers, and continue the highest-value educational task. Do not reset progress or silently alter private study plans.

---

**Success means a learner can understand, remember and independently use German in demanding academic contexts — not merely complete a large repository or a large number of exercises.**


## S16 tutor orchestration prototype

The Brain can assemble schema-validated local reference context packs for explanation and correction handoff. Correction retrieval maps confirmed error codes to topic IDs only; learner submissions, original spans and free-text feedback are not sent to retrieval. The packs preserve source provenance and review status, but are not generated lessons, answer keys, automatic grades or mastery decisions. Assistant-authored concept cards still require expert review.
