# S13 — Abstention diagnostics

Date: 2026-12-14. This is a measurement improvement, not a policy promotion.

## Why this work is needed

On the assistant-authored challenge-v2 set (33 positive, 12 unsupported queries), semantic E5 achieved Recall@5 0.8182 / MRR@5 0.6172 but abstained on only 0.6667 of unsupported queries. Calibration selected cosine floor 0.80, relative band 0.60 and lexical reranking weight 0.0. This means the current selected policy does not use lexical corroboration and its calibration-set success does not transfer reliably to the diagnostic set.

Do not respond by simply increasing the cosine threshold. A single similarity score is not a calibrated probability and cannot reliably distinguish in-domain paraphrases from semantically related but unsupported requests.

## Per-query diagnostics added

For every calibration, transfer and challenge case, the evaluator now reports:

- `semantic_candidate_count`: number of dense candidates before the acceptance gate.
- `semantic_top_cosine` and `semantic_second_cosine`: the two highest dense scores.
- `semantic_top_margin`: top score minus second score, when a second candidate exists.
- `semantic_top_topic`: topic of the top dense candidate.
- `lexical_candidate_count` and `lexical_top_bm25_score`: lexical candidate evidence, kept separate from cosine because the score scales differ.
- `lexical_top_topic` and `top_topic_agreement`: whether top lexical and semantic topics agree, when both exist.
- `accepted` / `abstained`: whether the current gated policy returned any evidence.

These fields are diagnostics only. They do not change ranking, thresholds, answer generation, or Brain routing. BM25 and cosine scores are not directly comparable.

## Next analysis

1. Review every false-accepted negative query and every false-rejected positive query.
2. Compare score/margin/agreement distributions across positives, unsupported requests, ambiguous cases and mixed-intent cases.
3. Design candidate rejection features only from training/calibration data; freeze a genuinely blind holdout before tuning.
4. Require qualified independent German-language review for relevance and citation entailment.
5. Keep semantic/gated retrieval experimental and lexical as the Brain default until independent evaluation passes.

## Guardrails

- Assistant-authored evaluation labels are not independent validation.
- A high cosine score is not proof of answerability.
- Lexical overlap is not proof of entailment.
- Retrieval relevance is not linguistic correctness.
- No threshold change, model promotion, learner-data indexing or S14–S18 work is authorized by this diagnostic addition.
