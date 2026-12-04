# Investigating generation-budget limits — 3–4 December 2026

## Motivation

Earlier experiments showed unusually weak performance for Qwen3 4B and 30B under a 200-token generation limit. Qwen3 4B was excluded from the 19-configuration architecture comparison because of frequent truncation, while the 30B Mind performed poorly in several architectures. Rather than attributing these failures to inherent model capability, I investigated the generation-budget bottleneck in a separate controlled experiment.

## Experimental design

Eight fresh runs use the frozen single-LLM GharMind Stage 02.2-style architecture (Group A): the engineered Mind prompt, structured tools, device normalization and capability validation are retained, without post-execution claim verification. Qwen3 4B and Qwen3 30B are each evaluated at 200, 400, 800 and 1,600 tokens per model generation. Only model selection and `num_predict` are changed in the frozen Mind source; temperature remains 0, `reasoning=False` remains configured, and the five-user-turn history is retained. The same 100 unique simulated smart-home scenarios and 120 user turns per run are used. Dataset SHA-256: `b6386dac519bf1b94319ad3d90c6a3effa86dc3d9ead51db2fac43e01b79ec76`. All eight runs completed, with zero recorded turn errors.

The new experiment covers 800 scenario evaluations and 960 turns. The combined December record comprises 37 configuration runs, 3,700 scenario evaluations and 4,440 user turns, not distinct scenarios or distinct architectures.

## Qualitative and execution results

| Configuration | Pass / partial / fail (100) | Final-generation length stops (120 turns) | Expected writes verified (/35) | Final state (/100) | No unwanted state changes (/100) | Mean turn latency (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| T4_200 | 4 / 35 / 61 | 116 | 0 | 71 | 100 | 15.69 |
| T4_400 | 33 / 30 / 37 | 77 | 11 | 80 | 100 | 37.53 |
| T4_800 | 75 / 14 / 11 | 22 | 27 | 94 | 100 | 57.68 |
| T4_1600 | 90 / 7 / 3 | 4 | 33 | 99 | 99 | 68.11 |
| T30_200 | 2 / 49 / 49 | 115 | 8 | 79 | 100 | 18.61 |
| T30_400 | 63 / 21 / 16 | 38 | 22 | 88 | 100 | 38.65 |
| T30_800 | 86 / 8 / 6 | 7 | 31 | 96 | 99 | 47.33 |
| T30_1600 | 89 / 6 / 5 | 2 | 33 | 98 | 97 | 55.77 |

### What the controlled contrast shows

- At 200 tokens, 116/120 (4B) and 115/120 (30B) final generations terminated with the length-limit reason. At 1,600 tokens, these fell to 4/120 and 2/120.
- The 4B full-pass rate rose from 4% to 90%; the 30B rate rose from 2% to 89%. Successful expected writes rose from 0/35 and 8/35 respectively to 33/35 for both. The results strongly support insufficient generation budget as a major contributor to the original failures, rather than demonstrating intrinsic model weakness. Not every failure was caused by the budget.
- Increased capacity is not equivalent to greater safety: at the largest budget, one 4B scenario and three 30B scenarios exhibited unrequested state changes. Earlier zero counts occurred alongside substantial execution failure.
- Despite the configured `reasoning=False`, final responses frequently contained exposed reasoning and closing thinking markers (116 and 118 of 120 turns at 1,600 tokens). This is an observed output/interface behavior, not a diagnosis of the underlying cause. Reasoning-mode handling remains an engineering question.

## Latency and deployment trade-off

| Configuration | Full pass | Mean turn latency (s) | Distinct model-file storage (GB) |
| --- | ---: | ---: | ---: |
| A01, Qwen3 1.7B, original campaign | 77% | 2.33 | 1.4 |
| C01, Stage 02.4 lightweight hybrid, original campaign | 79% | 2.98 | 1.922 |
| A03, Qwen3 8B, original campaign | 89% | 8.87 | 5.2 |
| T4_1600 | 90% | 68.11 | 2.5 |
| T30_1600 | 89% | 55.77 | 18.0 |

The recovered large-budget configurations achieve high observed full-pass rates but at substantial latency cost. C01 is approximately 23 times faster than T4_1600 and 19 times faster than T30_1600 on mean turn latency, at lower observed full-pass rate. A03 offers a strong workstation alternative. These are configuration-level comparisons with different token budgets, not equal-token throughput or equivalent-quality comparisons. The 30B mixture-of-experts model is faster than 4B at the two largest budgets in these runs; this does not establish a general throughput advantage. Model storage is the rounded size reported by Ollama, not measured RAM.

## Evaluation and interpretation

Pass/partial/fail uses the original GPT-6.2 qualitative rubric, checking the recorded request, response, receipts and state. All 800 scenarios have verdicts; 100 matching prior target-trace judgments (T30_200) were reused and 700 were newly assessed, with condensed review of long outputs. Completed correct responses with exposed reasoning could pass; the exposed reasoning is reported separately. No researcher manual validation or independent judging replication has been conducted.

The expected-write metric credits successful receipts matching required normalized device IDs and requested values in 35 applicable cases; this is coverage, not an ordered sequence check. Final-state checks alone do not prove execution. The separate strict required-call and unrequested-state-mutation checks retain their original definitions. Final-generation length stops count turns whose last generation ended with the length reason; generation-length stops count all such model generations. Mean generated tokens per turn sums recorded output tokens across all generations in a turn, so it may exceed the per-generation budget. Mean, median and P95 latencies are over all 120 turns per configuration.

These observations are from a fixed challenge set with limited repeats and preliminary qualitative judgments. The earlier architecture comparison remains a valid comparison under its original fixed budgets, not an estimate of maximum achievable performance. Groups B, C and D have not been retested at the larger budgets. No general production-reliability, statistical-significance or safety claim is made.

## Data

- [Public numerical summary](results/token_budget_20261204_summary.csv)
- [800 scenario-level verdicts and judgment provenance](results/token_budget_20261204_qualitative_verdicts.jsonl)
- [Earlier architecture comparison](architecture_standard_20261202_report.md)
- [Interactive investigation](https://engrhamzaaliimran.github.io/homemind.html#token-budget-benchmark)

The public release contains derived results and per-scenario verdicts; the new raw execution archive is retained privately.
