# Deutsch material quality register

Status: living review record, 2026-12-13. MAK is read-only. This register distinguishes user feedback, reported production observations, proposals and verified acceptance.

## Status vocabulary
- Accepted: explicitly approved for the stated scope.
- Verified: checked against actual evidence; not necessarily user-approved.
- Needs improvement: defect or user criticism recorded.
- Proposed: working hypothesis, not an approved standard.
- Untested: evidence missing.

## Iteration history

| Revision | Evidence | Outcome |
|---|---|---|
| R0 | Six-page PDF and six-slide prototype, prior conversation | Preliminary; incomplete visual QA |
| R1 | Six-page FRAME workbook and eight-slide presentation; prior conversation reports LibreOffice rendering and overview inspection | User: "got better but still not proper". Not accepted as final. PDF font fallback reported; native Office and learner testing pending. |
| R2 | In-chat cover, vocabulary and grammar specimens; 120-minute lesson proposal | Proposed only; no revised files or acceptance yet |

## Quality levels

| ID | Level | Current status | Acceptance check |
|---|---|---|---|
| Q01 | Architecture | Accepted | Deutsch owns pedagogy; MAK read-only upstream; consult current guidance before production |
| Q02 | Visual identity | Needs improvement | User finds R1 insufficiently FRAME-like; verify exact tokens, Inter coverage, purposeful accent and coherent hierarchy |
| Q03 | Editorial layout | Needs improvement | User finds spacing and layout unprofessional; inspect every page at full size for grid, alignment, line length, whitespace and clipping |
| Q04 | German knowledge | Needs improvement | User finds content shallow; verify definitions, register, morphology, collocations, examples and answer keys |
| Q05 | Textbook experience | Needs improvement | User says R1 does not feel like professional textbook; use coherent unit progression, differentiated page types, navigation and usable response space |
| Q06 | Grammar pedagogy | Proposed | Explain mechanism, preserve meaning in transformations, progress from worked example to independent transfer |
| Q07 | Vocabulary pedagogy | Proposed | Context, semantic distinctions, collocations, productive recall and delayed review |
| Q08 | TestDaF alignment | Untested for R2 | Label formative tasks; verify task-specific claims against official sources; no unofficial TDN conversion |
| Q09 | Technical output | Untested for R2 | Open and render every deliverable; inspect fonts, German glyphs, clipping, editable slides and answer separation |
| Q10 | Learner outcome | Untested | Actual learner response, error analysis and delayed transfer; no efficacy claim from synthetic data |
| Q11 | User acceptance | Needs improvement | Obtain explicit feedback on actual revised artifacts before calling template approved |

## R2 working proposal
- 120 minutes: Einstieg 5, Wortschatz 20, Lesen 15, Grammatik 20, Anwendung 15, Schreiben 25, Sprechen 10, Wiederholung 10.
- Approximately 12–16 workbook pages; separate solutions; companion deck teaches rather than copies the workbook.
- 12–15 lexical units, two connected grammar concepts, original academic text, guided and independent tasks.
- Asymmetric editorial grid, Inter, Paper/Ink/Signal, semantic illustrations, distinct page roles. These are local adaptations, not new MAK rules.
- Check the nominalization example for preservation of agency and causal meaning; alternatives may be valid.

## Upstream evidence for R2 proposal
Retrieved MAK guidance in the preceding design turn; these are Git blob IDs, not repository commit IDs. Relevant excerpts were inspected; full external design references were not reopened, and no source-specific prescriptions are asserted.
- AGENTS.md: 63f70620a337d514b9835237b7b41dbc131dcdac
- standards/academic-quality.md: 4c0d16d8256376804e2ff4c7ce9861525bf80feb
- standards/source-integrity.md: 81a652002c361c966995b4104323f449383e7914
- skills/design-learning/SKILL.md: 6bb97e0a6653281d622b58a2184c5caf535e8ef1
- skills/design-grid-systems/SKILL.md: 143bd1f4cd7442f79d8f58f5b97902ad53ef08bd
- skills/design-typography/SKILL.md: 4b080f51ac65023a343eaa271479680bd8450757
- skills/design-visual-hierarchy/SKILL.md: 3f018590c7b87c23ef9087a2ca355d5f3e468ee7
- skills/design-slide-rhythm/SKILL.md: ef88bf66fd2eec4bade60ba9dd613fd0e72d2637
- skills/frame-presentations/SKILL.md: 51ed63f78c565eaf324ff13911400ae66d1d97a7
- design/frame-guidebook.md: baa7fe6f7e389ac7c3745e73f7ed3c72068e0504

## Required record for every future revision
Record revision/date, objective, upstream paths and revisions, artifact identifiers, changed variables, exact page/slide defects, actual checks and results, unresolved limitations, user feedback, acceptance status and next corrective action. Preserve earlier feedback; append new evidence rather than rewriting history. A rendered file is not automatically approved. Keep private learner evidence outside the public repository.

## R2 production evidence — 2026-12-13
Produced local Deutsch_R2_Workbook.pdf (14 pages) and Deutsch_R2_Companion.pptx (14 editable slides). PDF and LibreOffice slide export rendered to PNG; all 28 pages/slides inspected in overview montages, not full-size. Current MAK tree and 13 guidance files retrieved; blob IDs for previously recorded paths unchanged. Relevant excerpts and earlier guidance consulted, not a fresh full external-source audit. No MAK writes.

| Level | R2 finding | Next action |
|---|---|---|
| Q01 | Read-only architecture maintained | Retain |
| Q02 | Paper/Ink/Signal and Inter slide specification; PDF DejaVu Sans fallback | Resolve Inter PDF embedding; improve composition |
| Q03 | Overview shows repetitive single-column workbook, large unused lower areas and tight transitions after answer lines; slides remain predominantly text | Refine page grid, spacing and meaningful native diagrams; inspect full size |
| Q04 | 12 lexical units, four-paragraph original reading, two grammar concepts, model essay | Independent linguistic review and richer semantic contrasts |
| Q05 | 120-minute sequence, writing space and separate solutions on pages 13–14 | Improve differentiated textbook page types and navigation |
| Q06 | Nominalization and concession with case and syntax explanations | Review semantic preservation and alternatives |
| Q07 | Collocations, examples and recall; delayed review proposed | Add learner evidence and more semantic comparisons |
| Q08 | Formative label, no TDN conversion | Official task alignment not validated |
| Q09 | 14-page PDF and 14-slide LibreOffice export successfully rendered; overview inspection only | Full-size QA, native PowerPoint compatibility and PDF font issue pending |
| Q10 | Untested | Actual learner pilot |
| Q11 | Pending user review | Do not approve template yet |

No external empirical data or textbook extracts used. Local artifacts not published to GitHub. R2 is a produced pilot, not an accepted final standard.

## R2 user feedback and R3 direction — 2026-12-13
User feedback: "got much better still i think it can get better". R2 is positively received relative to R1, but final acceptance is not granted. No individual quality level is newly approved by this general feedback.
R3 proposed priorities (assistant assessment, not additional user criticisms): resolve Inter PDF embedding; replace repetitive single-column composition with purposeful editorial grids; develop native explanatory diagrams and varied slide rhythm; deepen semantic contrasts and progressive practice; inspect every page and slide at full size. Preserve R2 instructional coverage and separate solutions. Compare equivalent R2/R3 pages before template approval. No R3 artifact produced yet. MAK remains read-only.
