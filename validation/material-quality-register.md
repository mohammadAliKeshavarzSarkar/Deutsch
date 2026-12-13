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


## R4 production evidence — 2026-12-13
Prior assistant delivery record: local 14-page workbook PDF and 14-slide PPTX. Claimed Inter embedding and LibreOffice rendering; page 5/7 headings corrected. Subsequent comparison in the R5 production session confirmed R4 PDF existed; its font embedding was not independently re-audited here. R4 user review was invited; no explicit acceptance recorded.

## R5 production evidence — 2026-12-13
Produced:
- `/mnt/data/Deutsch_R5_Workbook.pdf` — 15 A4 pages, ReportLab Platypus.
- `/mnt/data/Deutsch_R5_Companion.pptx` — 14 slides, 239 native PowerPoint shapes/text objects.

Current MAK read-back performed before R5 work. Paths/revisions consulted:
- AGENTS.md: 63f70620a337d514b9835237b7b41dbc131dcdac
- standards/academic-quality.md: 4c0d16d8256376804e2ff4c7ce9861525bf80feb
- standards/source-integrity.md: 81a652002c361c966995b4104323f449383e7914
- design/frame-guidebook.md: baa7fe6f7e389ac7c3745e73f7ed3c72068e0504
- design/iconography.md: 6c79292bba8dba97ea3f7b2bf4388dae4b5aaa91
- skills/design-learning/SKILL.md: 6bb97e0a6653281d622b58a2184c5caf535e8ef1
- skills/design-grid-systems/SKILL.md: 143bd1f4cd7442f79d8f58f5b97902ad53ef08bd
- skills/design-typography/SKILL.md: 4b080f51ac65023a343eaa271479680bd8450757
- skills/design-visual-hierarchy/SKILL.md: 3f018590c7b87c23ef9087a2ca355d5f3e468ee7
- skills/design-slide-rhythm/SKILL.md: ef88bf66fd2eec4bade60ba9dd613fd0e72d2637
- skills/frame-presentations/SKILL.md: 51ed63f78c565eaf324ff13911400ae66d1d97a7

Changes: richer 12-unit lexicon with collocations and semantic contrasts; explicit original/hypothetical reading text; distinct reading, grammar, error diagnosis, writing, speaking and answer-key pages; improved two-column vocabulary cards; native editable PowerPoint learning diagrams and cards; corrected grammar explanation for bei + Dativ (condition/circumstance) and consistent sample transformations.

QA evidence: PDF has 15 A4 pages; all pages rendered to a montage and visually reviewed at overview scale. PPTX converted successfully through LibreOffice to a 14-page PDF; all 14 slides reviewed in a montage. Programmatic shape-bounds check: 239 shapes, zero off-slide objects. PDF text extraction: 13,517 characters. Embedded fonts verified with pdffonts: DejaVu Sans and DejaVu Sans Bold are embedded; Helvetica is not embedded. PowerPoint declares Inter but font availability on recipient machines is unverified.

| Level | R5 finding | Status / next action |
|---|---|---|
| Q01 | MAK read-only; German pedagogy and production separation retained | Verified for this iteration |
| Q02 | Paper/Ink/Signal applied; slide Inter specified | Partial; PDF uses DejaVu Sans fallback, not Inter |
| Q03 | Two-column vocabulary cards, varied page types, clear hierarchy; workbook still intentionally leaves writing space | Improved; full-size close inspection still needed |
| Q04 | 12 lexical units, collocations, semantic distinctions, original reading, grammar and argumentation | Improved; independent expert linguistic review pending |
| Q05 | 15-page workbook, 14-slide companion, separate solution page | Improved; learner usability untested |
| Q06 | Nominalization, case, concessive clauses and verb position explained | Improved; teacher review pending |
| Q07 | Meaning, collocations, examples, semantic comparisons and retrieval | Improved; spaced review outcome untested |
| Q08 | Explicit formative label; no official TDN conversion | Official TestDaF alignment unverified |
| Q09 | PDF and PPTX render; 0 out-of-bounds slide shapes | Partial; PowerPoint desktop opening and full-size QA pending; PDF font fallback is a regression from claimed R4 Inter embedding |
| Q10 | No real learner data used | Untested |
| Q11 | R5 delivered for user review | Pending |

No MAK files changed. No R5 binaries uploaded to GitHub. R5 is a produced revision, not an approved template. The user asked for further improvement; final acceptance is not implied.


## R6 — Layout and alignment revision — 2026-12-13
User feedback on R5: spacing, alignment, justified text, and placement remained unsatisfactory. R6 addresses layout rather than adding curriculum scope.

### R6 production evidence
- Created `Deutsch_R6_Workbook.pdf`: 15 pages, rebuilt from R5 text with revised reading-page paragraph measure and full justification on the four long reading paragraphs, aligned numbered gutter, improved callout consistency, additional vocabulary application panels, and a clearer writing grid.
- Created `Deutsch_R6_Companion.pptx`: 14 editable slides. Normalized text-frame insets, wrapping, vertical alignment for short labels, and Inter font declarations.
- PDF was rendered to a 15-page overview montage and visually inspected. PowerPoint was exported with LibreOffice to a 14-page PDF and inspected as a slide montage. All slide objects were checked against slide bounds; none were outside the canvas.
- PDF embeds DejaVu Sans Unicode, not Inter. The PPTX declares Inter but actual rendering depends on the recipient's installed font. This remains a known typography limitation.
- R6 visual review is an overview-level inspection, not a line-by-line independent linguistic proofread. The source learning content is substantially inherited from R5; no claim of a new independent German content audit is made.

| Quality level | R6 status | Remaining work |
|---|---|---|
| Q01 Architecture boundary | MAK unchanged | Continue read-only |
| Q02 Visual identity | Consistent red/ink/paper system and navigation marker | Refine restrained accent use |
| Q03 Layout and spacing | Revised reading measure, aligned gutters, application panels and writing grid | Further page-specific balance; user review |
| Q04 German depth | R5 instructional scope retained | Independent linguistic review |
| Q05 Textbook experience | Better page navigation and task spaces | Learner pilot |
| Q06 Grammar | R5 grammar explanations retained | Review semantic equivalence and alternatives |
| Q07 Vocabulary | 12 lexical units and collocations retained; application panels added | Review examples and retrieval effectiveness |
| Q08 TestDaF alignment | Formative only; no TDN claims | Official task mapping not validated |
| Q09 Technical rendering | 15-page PDF and 14-slide PPTX rendered; no slide objects out of bounds | Cross-device/font check |
| Q10 Learning effectiveness | Untested | Actual learner pilot |
| Q11 User acceptance | Pending | Await user review; do not approve master template |

No MAK files or architecture were modified. R6 is a layout revision, not a final approved textbook standard.


## R7 — Remove decorative page-edge strip (2026-12-13)
User explicitly rejected the full-height red left-edge line on every page. Required local Deutsch rule: clean uninterrupted margins; no decorative page-edge borders or replacement ornaments. Accent color remains available for functional emphasis. Removed the exact PDF drawing stream on all 15 pages of R6, producing local Deutsch_R7_Workbook.pdf. Rendered before and after using PyMuPDF: identical extracted text on every page, pixel equality outside the leftmost six pixels at 72 dpi, changed edge pixels on every page, and no remaining full-height five-point strip. PPTX unchanged. MAK guidance retrieved again (AGENTS, README, academic/source standards, design-learning and source catalog, grid, typography, hierarchy, FRAME skill and guidebook); tool output was truncated, so full fresh review and revision pinning are not established. No new typography or pedagogy changes; inherited font and spacing limitations remain. Q02/Q03/Q11 pending user acceptance. MAK unchanged.


## R8 — Editorial reflow (2026-12-13)
User feedback on R7: got better; authorized R8. Rebuilt workbook from R5 source text to avoid inherited R6 overlay artifacts while preserving R7 clean margins. Local Deutsch_R8_Workbook.pdf, 17 pages, WeasyPrint, German language tag and automatic hyphenation for justified prose, Inter Regular/Bold embedded (pdffonts verified), 11pt main body, 23mm horizontal margins, open vocabulary grid, no decorative edge borders, expanded response space, writing continuation and vocabulary answer key. All 17 pages rendered via PyMuPDF and inspected in overview montage; no obvious clipping at overview scale. Full-size linguistic/hyphenation audit and learner testing pending. PPTX unchanged; R8 scope limited to workbook. MAK AGENTS, README, academic/source standards, design-learning, source catalog, grid, typography, hierarchy and guidebook retrieved; output truncation limits full fresh review. No external source-specific claims or MAK changes. User acceptance pending; not an approved template.

## Visual direction approval — 2026-12-13
User approved R8 direction conditional on no decorative red left sidebar, then explicitly authorized finalization. Current local R8 PDF inspected: 17 pages, no narrow vertical drawing rectangles (width <10 pt, height >20 pt), and zero red-dominant pixels on all 17 pages at 72 dpi (R>150, R-G>65, R-B>65). Page 4 visually inspected. No border edit necessary on this exact file; retain R8 unchanged. Approved design direction, not blanket approval of pedagogical content, full-size proofreading or technical release. MAK guidance retrieved in excerpts, no MAK changes. Future focus German pedagogy and TestDaF.
