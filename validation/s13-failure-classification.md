# S13 failure classification

Baseline: 3b19b8e1a6b441d9e79d4dc1716fa74536a9fb83. Regression and semantic workflows 49242219479 and 49242219740 passed on that revision. Challenge-v2 had six positive topic misses and four unsupported accepts. These are assistant-authored diagnostics, not independent evidence.

The evaluator now classifies each case as complete hit, positive abstention, rank cutoff, policy filtered, lexical-only candidate, candidate missing, unsupported accepted or unsupported abstained. For multi-topic misses the first applicable category wins; this is a triage label, not a causal proof. Counts are emitted per evaluation set. Gold labels are used only in evaluation, never live retrieval. No threshold or routing change. New revision CI pending; independent review remains blocked. S13 stays open.
