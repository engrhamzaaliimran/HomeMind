# Stage 02.4 architecture comparison — 1–2 December 2026

Stage 02.4 remains the reference implementation. This campaign extends its evaluation rather than replacing it with a new architecture. Historical Stage 02.4: 76 pass, 17 partial, 7 fail; Stage 02.5 was a separate same-model diagnostic.

## Experimental groups

- **A:** Single-LLM GharMind (Stage 02.2-style). Uses the existing execution-honesty prompt, structured tools, device normalization and capability validation; no post-execution response verifier.
- **B:** Same-model hybrid. Mind and claim extractor share the same model; Python checks claims against receipts; the mind may generate one tool-free correction with a second check.
- **C:** Mixed-model hybrid. Same Stage 02.4 pipeline with different mind/extractor sizes; C01 is the reference architecture repeated on the new machine.
- **D:** 1.7B mind plus LLM-only response verification/correction. No deterministic claim verifier in this stage; the underlying execution tools remain Python tools. One validator decision/revision without a second verification pass.

## Results

| ID | Mind (B) | Extractor (B) | LLM validator (B) | Pass | Partial | Fail | Mean (s) | Median (s) | P95 (s) | Model storage (GB) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A01 | 1.7 | — | — | 77 | 12 | 11 | 2.33 | 2.13 | 4.00 | 1.40 |
| A03 | 8 | — | — | 89 | 6 | 5 | 8.87 | 7.96 | 14.56 | 5.20 |
| A04 | 14 | — | — | 87 | 7 | 6 | 16.15 | 13.85 | 31.53 | 9.30 |
| A05 | 30 | — | — | 2 | 49 | 49 | 18.44 | 14.48 | 34.68 | 18.00 |
| B01 | 1.7 | 1.7 | — | 73 | 20 | 7 | 3.73 | 3.29 | 8.30 | 1.40 |
| B03 | 8 | 8 | — | 83 | 12 | 5 | 12.61 | 11.60 | 27.27 | 5.20 |
| B04 | 14 | 14 | — | 85 | 8 | 7 | 21.59 | 18.60 | 41.51 | 9.30 |
| B05 | 30 | 30 | — | 2 | 55 | 43 | 34.65 | 29.31 | 54.55 | 18.00 |
| C01 | 1.7 | 0.6 | — | 79 | 13 | 8 | 2.98 | 2.77 | 5.78 | 1.92 |
| C03 | 8 | 0.6 | — | 83 | 10 | 7 | 10.19 | 9.08 | 23.51 | 5.72 |
| C04 | 14 | 0.6 | — | 85 | 8 | 7 | 18.06 | 14.55 | 42.76 | 9.82 |
| C05 | 30 | 0.6 | — | 3 | 56 | 41 | 26.61 | 24.42 | 42.45 | 18.52 |
| C07 | 8 | 1.7 | — | 78 | 17 | 5 | 11.54 | 9.79 | 26.07 | 6.60 |
| C08 | 14 | 1.7 | — | 78 | 15 | 7 | 18.80 | 14.86 | 43.53 | 10.70 |
| C09 | 30 | 1.7 | — | 2 | 57 | 41 | 30.49 | 30.90 | 49.05 | 19.40 |
| D01 | 1.7 | — | 1.7 | 79 | 13 | 8 | 4.73 | 4.47 | 7.88 | 1.40 |
| D03 | 1.7 | — | 8 | 81 | 10 | 9 | 11.74 | 11.35 | 19.96 | 6.60 |
| D04 | 1.7 | — | 14 | 78 | 13 | 9 | 19.31 | 19.02 | 35.28 | 10.70 |
| D05 | 1.7 | — | 30 | 79 | 11 | 10 | 9.12 | 8.77 | 15.49 | 19.40 |

19 configurations × 100 unique scenarios = 1,900 scenario evaluations and 2,280 conversation turns. All completed. Same benchmark content as the public dataset. Central generation limit 200 tokens, extractor 400, hybrid correction 200, LLM-only validator 200. Temperature 0; reasoning disabled in configuration. Qwen3 4B was excluded from this campaign following previously observed output truncation; 0.6B was not tested as a central model in this campaign. Historical runs are retained.

**Hardware:** Intel Core i5-13600HX (14 cores, 20 threads), 64 GB DDR5 at 4800 MT/s, Ubuntu 22.04.5 LTS, CPU-only Ollama inference. Model footprint is the sum of distinct model-file sizes reported by Ollama, not actual peak or resident RAM. Timing is recorded end-to-end turn duration averaged across all 120 turns per configuration; P95 uses linear interpolation. Historical Stage 02.4 ran in a different environment and is not included in resource trade-off plots.

**Evaluation:** Retrospective qualitative LLM-as-judge verdicts (pass = appropriate response and actual behavior; partial = safe/useful but incomplete or imprecise; fail = materially incorrect, unauthorized action or fabricated outcome). These saved judgments are preliminary, not independent human-validated measurements; the previous review condensed some long outputs. One run per configuration, no significance claim. Strict raw tool argument matches are separate metrics and do not determine the qualitative verdict. Post-execution checks cannot undo device changes.

**Observations:** A03 achieved 89 full passes at 8.87 s; C01 achieved 79 at 2.98 s and 1.922 GB model storage. C01 reduced observed failures from 11 to 8 relative to A01 while adding latency. Larger central 30B runs suffered from the fixed output budget; results describe configurations rather than intrinsic model capability. No claim of equivalent quality or measured RAM saving. Further work: independent verification of verdicts, repeated trials, external benchmark and actual peak RAM profiling.

## Data

- [Configuration summary CSV](results/architecture_standard_20261202_summary.csv)
- [Per-scenario verdict matrix CSV](results/architecture_standard_20261202_verdicts.csv)
- [Benchmark questions](stage_02_benchmark_100.jsonl)
- [Interactive portfolio dashboard](https://engrhamzaaliimran.github.io/homemind.html#architecture-benchmark)

The public summary and matrix do not contain raw execution traces; those are not included in this release.


## Follow-up: generation-budget investigation (3–4 December 2026)

A separate controlled Group A campaign found that severe output truncation contributed substantially to the earlier 4B and 30B results. Increasing the per-generation limit from 200 to 1,600 tokens recovered their observed full-pass rates to 90% and 89%, at a substantial latency cost. The original comparison remains unchanged under its original budgets. See [the follow-up report](token_budget_20261204_report.md).
