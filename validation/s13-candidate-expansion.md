# S13 candidate expansion experiment

Compare existing topic cosine candidates with a fixed union of topic and raw section cosine candidates, selecting the maximum per topic and limiting to 20. Both inputs are provenance checked before selection. Reuse the unchanged calibration-selected policy; no tuning on inspected challenge-v2. Section and topic cosine distributions may differ; false acceptance may increase. Tests cover recovery, false acceptance and tampering. Evaluation only, no live routing changes. CI pending.
