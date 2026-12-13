# S13 — Hybrid retrieval challenge and offline encoder

Date: 2026-12-13. Starting main: fab845b.

Implemented and readback-verified:
- 0dd8e4a: challenge-v1, 14 positive and 4 unsupported queries, conservative assistant-authored judgments, per-query recall, RR, negative abstention and latency.
- 160475b: optional offline E5 encoder (local trusted model path, safetensors, no remote code), normalized 384-dimensional vector search, provenance-checked reciprocal rank fusion.
- cda19ec: four tests of challenge, synthetic vector mechanics, fusion and missing model gate.
- 332cbec: three-way comparison CLI with explicit local model directory.
- 03db92e: isolated CPU semantic benchmark workflow; pinned public model revision and safetensors allowlist. No learner or textbook data, no hosted inference API.

Model source inspected 2026-12-13: https://huggingface.co/intfloat/multilingual-e5-small (MIT per model card; query/passage prefixes, masked mean pooling, 384 dimensions, 512-token limit); verified file tree https://huggingface.co/intfloat/multilingual-e5-small/tree/fd1525a9fd15316a2d503bf26ab031a61d056e98. Model weights not committed. Runtime offline only; separate CI provisioning downloads public weights and dependencies.

## Executed lexical baseline

[CI run 49145277639](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49145277639), tested revision cda19ec334d5e65692bd3f83429e224026323de7:
- Ubuntu job 151179379068: 119/119, 0.114s; challenge mean query 0.06794ms.
- Windows job 151179378834: 119/119, 0.098s; challenge mean query 0.03741ms.
- Both validators passed: 86 references, 18 grammar, 15 vocabulary, 2 schemas, 42 vocabulary packages.
- Both logs: Recall@5 0.21428571428571427, MRR@5 0.16071428571428573, negative abstention 0.75. Contrast with 1.0/1.0 on the easier 14-query development set; different query sets, not a regression in the same test. Coverage and paraphrase weaknesses exposed; corpus shallow.

## Pending

Actual semantic model execution [run 49145378893](https://github.com/mohammadAliKeshavarzSarkar/Deutsch/actions/runs/49145378893) was in progress at last inspection. Its results are not established. Synthetic vector tests only verify mechanics, not semantic quality. Cosine threshold 0.8 is provisional; calibrate on separate development data, compare on frozen challenge, measure false retrievals and inspect per-case failures. E5-compatible dimension check does not authenticate arbitrary local model files; caller must provision trusted weights. Hybrid fusion alone does not guarantee grounded claims. Default Brain continues using BM25 until real model evaluation supports a change. Next run should inspect actual CI logs, fix failures, compare metrics and decide routing; then expand corpus and develop private memory. No change to MAK, learning artifacts or automations.
