# S15 — Public source-link and topical relevance audit

Date: 2026-12-13. Scope: the 12 assistant-authored grammar concept cards currently in `knowledge/grammar/concept-cards.json`.

## What was checked

All currently listed IDS grammis URLs for these 12 cards were opened successfully in the public web interface. Titles and page content were checked for topical relevance to the card. This is a link-accessibility and topical-support check only; it is not an independent linguistic review, a claim-by-claim entailment audit or permission to reproduce copyrighted material.

| Topic | Main public references | Relevance checked |
| --- | --- | --- |
| G02 Adjektivdeklination | `systematische-grammatik/276`; `kontrastive-grammatik/3627`; `progr@mm/4067` | Adjective inflection by case, gender and number; strong/weak patterns and mixed-pattern classification. |
| G03 Präpositionen und Kasusrektion | `systematische-grammatik/210`; `sgt/2262` | Prepositions govern the case of their dependent phrase; local two-way prepositions distinguish location and direction. |
| G04 Verbvalenz und Präpositionalobjekte | `terminologie/208`; `systematische-grammatik/2877`; `systematische-grammatik/4540`; `progr@mm/6876` | Prepositional objects, verb valency and distinction from free adverbials. |
| G07 Verbposition und Satzklammer | `systematische-grammatik/748`; `progr@mm/6840` | Word order, left/right bracket and finite/non-finite verb placement. |
| G08 Konnektoren | `systematische-grammatik/366`; `systematische-grammatik/2109`; `systematische-grammatik/2602`; `praepositionen/299304` | Functional connector classes, concessive clauses and adverbial connector use. |
| G09 Relativsätze | `terminologie/611`; `systematische-grammatik/1643` | Relative clauses, agreement with the antecedent and case from the relative element's function. |
| G10 Passiv | `sgt/2237`; `terms/view/290` | Process, stative and recipient passive; werden-passive. |
| G11 Konjunktiv I und indirekte Rede | `terms/view/400`; `systematische-grammatik/1004`; `fragen/6829`; `sgt/2233` | Konjunktiv I in indirectness contexts, public reporting, indicative alternatives and Konjunktiv II replacement. |
| G12 Nominalisierung | `vggf/2249` | Morphological/syntactic nominalization and nominal style. |
| G13 Partizipialattribute | `sgt/2240`; `terminologie/639`; `terminologie/35` | Participle I/II, participial phrases and attributive function. |
| G14 Infinitivkonstruktionen | `terminologie/909`; `progr@mm/6852` | Infinitive constructions with/without `zu`, `um ... zu`, `ohne ... zu` and subject interpretation. |
| G15 Nomen-Verb-Verbindungen | `systematische-grammatik/514` | Nominalization verbs and functional-verb constructions. |

All URLs use the IDS grammis domain. The full links remain in each card's `source_refs` array. The newly added references strengthen coverage for G02, G03, G04, G08 and G11.

## Editorial correction made

G08 previously stated too categorically that `trotzdem` is an adverb. The card now distinguishes the common adverb-connector use with verb-second word order from contexts in which `trotzdem` may also occur as a subjunction. Learners are instructed to identify the syntactic function in context rather than memorize a single word-class label.

## Limits and required review

- The 12 cards remain `needs_human_review`; no card has been promoted to verified.
- A working URL and matching page title do not prove that every sentence in a card is entailed by that source.
- Each card still needs a qualified German-language reviewer to check rule precision, examples, exceptions, register, terminology and source-to-claim mapping.
- Where grammis presents alternative analyses or terminology, the card must preserve that variation rather than turn one analysis into an absolute rule.
- Do not copy source passages, answer keys or licensed textbook material into the repository. Keep original explanations concise and cite the source.
- The other 21 topics do not yet have equivalent source-linked concept cards.

## Next S15 actions

1. Add claim-level source locators or notes for each card.
2. Obtain independent linguistic review and record reviewer status without exposing personal data.
3. Expand concept cards to the remaining grammar topics and create source-linked vocabulary entries.
4. Add contrastive examples, counterexamples and transfer tasks, keeping answers separate from prompts.
5. Keep retrieval and tutor default behavior unchanged until the expanded corpus and independent evaluation justify a promotion.


## Regression evidence

[Deutsch regression run 49152178558](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49152178558) tested revision `50647a27514fd40768aae0b15c32bf96aed7b440`:
- Ubuntu: 154/154 tests passed; repository validator passed.
- Windows: 154/154 tests passed; repository validator passed.
- The concept-card tests enforce the document-level `needs_human_review` gate, unique IDS-domain references and the G03/G04/G08/G11 source distinctions.

These tests verify repository structure and recorded metadata. They do not replace the human linguistic review listed above.
