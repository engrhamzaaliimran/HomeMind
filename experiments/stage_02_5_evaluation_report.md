# GharMind Stage 02.5 — Single-model extractor ablation

**Run:** 1 December 2026 · [Full 100-scenario trace](results/stage_02_eval_20261201_094606.jsonl) · [Stage 02.4 baseline](stage_02_4_evaluation_report.md)

## Question and method

Can reusing Qwen3 1.7B for claim extraction as well as agent execution and correction reduce the number of resident model weights without compromising response verification? This is a straightforward diagnostic ablation, not a new verification algorithm.

Run from the repository root:

```bash
HOMEMIND_CLAIM_MODEL=qwen3:1.7b python src/03_run_evidence_correction_evaluation.py
```

The existing Stage 02.4 runner, prompts, tools and deterministic verifier are retained. The trace records identical agent-source, system-prompt and dataset hashes to the baseline. The baseline report documents 0.6B extraction; the new extractor identity is based on the executed command, since the runner does not log it independently.

## Results

Same 100 scenarios / 120 user turns. Counts are verification decisions, not accuracy.

| Metric | 02.4 (0.6B extractor) | 02.5 (1.7B extractor) |
| --- | ---: | ---: |
| Accepted unchanged | 88 | 81 |
| Keyword-gate bypass | 21 | 21 |
| Correction attempts | 11 | 18 |
| Revisions accepted | 3 | 3 |
| Conservative fallbacks | 8 | 15 |
| Expected final-state checks passed | 98/100 | 98/100 |
| No unrequested state mutation | 98/100 | 98/100 |
| Sum of recorded scenario durations (s) | 585.188 | 762.025 |
| Median scenario duration (s) | 4.945 | 5.388 |
| Nominal distinct parameters | 2.3B | 1.7B |

Fallbacks increased by 7 (87.5% relative); summed recorded duration increased by 30.2%. The nominal parameter count falls by approximately 26.1%, but peak memory was not measured, and resident memory depends on runtime behavior. These are separate runs, not a controlled frozen-output comparison; timings may reflect hardware/runtime differences. No new qualitative pass/partial/fail scoring was performed.

## Error analysis

- HM040 and HM045 improved relative to the baseline; HM009 and HM084 still falsely reject valid unlock confirmations.
- Correct read-only answers in HM023/HM024/HM027/HM028/HM033 triggered fallbacks. State/action confusion is a key failure mode; HM036 and HM038 expose additional extraction difficulties.
- HM068 and HM099 returned unsupported completion claims despite accepted revisions; both second extractions were empty. Acceptance is not evidence of correctness.
- HM061 and HM064 also newly ended in fallback. The verification stage remains post-execution; identical aggregate state-check counts do not establish safe actions.

## Decision

Retain Stage 02.4 as the reference configuration; record Stage 02.5 as a negative ablation. Reusing the larger model is not supported as a reliability improvement by this run. Next, isolate extraction behavior on frozen responses and receipts, refine claim representation (polarity, state/action/history, omissions), and record actual memory, extractor identity and latency under controlled conditions. No production or safety guarantees are claimed.
