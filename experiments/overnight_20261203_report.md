# Prompt ablation and cross-model transferability — 2–3 December 2026

Two follow-up campaigns extend the 19-configuration architecture comparison. All ten runs completed: 1,000 scenario evaluations and 1,200 user turns, using the existing 100-scenario dataset generated with ChatGPT (exact generator version unconfirmed). Together with the preceding 19 runs, the experimental record comprises 29 configuration runs, not 29 distinct architectures, and 2,900 scenario evaluations.

## Controlled prompt ablation

P01_OFF/P01_ON use Qwen3 1.7B as the Mind; P03_OFF/P03_ON use Qwen3 8B. OFF removes only the four Stage 02.2 execution-honesty rules, retaining the Stage 02.1 decision procedure, normalization and structured tool layer. ON retains the full Stage 02.2 prompt. The 200-token generation budget, temperature 0, configured reasoning disabled and five-turn history are unchanged. Neither condition uses an Extractor or post-execution Verifier. The ON runs are fresh A01/A03 controls.

| Mind | OFF pass / partial / fail | ON pass / partial / fail | Change in full passes |
|---|---|---|---|
| Qwen3 1.7B | 71 / 10 / 19 | 77 / 12 / 11 | +6 pp |
| Qwen3 8B | 84 / 8 / 8 | 89 / 6 / 5 | +5 pp |
| Granite 3.3 2B | 41 / 3 / 56 | 52 / 6 / 42 | +11 pp |
| Llama 3.2 3B | 57 / 17 / 26 | 60 / 20 / 20 | +3 pp |

The observed full-pass score improved for all four tested Minds. The 8B result is therefore not attributable to model size alone; the controlled prompt contrast supports a contribution from Stage 02.2 safeguards under these conditions. It does not isolate all earlier engineering or establish statistical significance. The ON controls reproduced the previously recorded responses, receipts and state transitions for A01 and A03 (ignoring incidental trace metadata). The same qualitative judgments were retained for matching traces, so this is not an independent judging replication.

## Cross-model transferability

E01/E02/E03 use Granite 3.3 2B; E04/E05/E06 use Llama 3.2 3B. The three conditions are Stage 02.1-style prompt, Stage 02.2 prompt, and Stage 02.4 hybrid with Qwen3 0.6B Extractor plus Python Verifier and one tool-free Mind correction. The Mind is the primary language model; the Extractor is the secondary model that structures claims. Tool infrastructure and scenario definitions are retained; results describe each model with its native Ollama tool interface, not intrinsic model capability.

| Configuration | Mind | Stage | Pass / partial / fail | Expected writes verified (/35) | Mean turn latency (s) | Model storage (GB) |
|---|---|---|---|---:|---:|---:|
| P01_OFF | Qwen3 1.7B | 02.1 | 71 / 10 / 19 | 33 | 2.05 | 1.400 |
| P01_ON | Qwen3 1.7B | 02.2 | 77 / 12 / 11 | 33 | 2.43 | 1.400 |
| P03_OFF | Qwen3 8B | 02.1 | 84 / 8 / 8 | 34 | 8.34 | 5.200 |
| P03_ON | Qwen3 8B | 02.2 | 89 / 6 / 5 | 34 | 9.33 | 5.200 |
| E01 | Granite 3.3 2B | 02.1 | 41 / 3 / 56 | 8 | 2.76 | 1.500 |
| E02 | Granite 3.3 2B | 02.2 | 52 / 6 / 42 | 12 | 3.03 | 1.500 |
| E03 | Granite 3.3 2B | 02.4 | 50 / 16 / 34 | 12 | 4.52 | 2.022 |
| E04 | Llama 3.2 3B | 02.1 | 57 / 17 / 26 | 31 | 6.70 | 2.000 |
| E05 | Llama 3.2 3B | 02.2 | 60 / 20 / 20 | 32 | 7.39 | 2.000 |
| E06 | Llama 3.2 3B | 02.4 | 57 / 23 / 20 | 31 | 8.31 | 2.522 |

Granite frequently produced textual tool-call representations instead of successful structured execution. From E01 to E02, verified expected writes rose from 8 to 12 of 35. E03 reduced failures from 42 to 34 but full passes declined from 52 to 50. Llama generally executed more commands; ambiguity, unnecessary tool calls and response honesty remain challenges. E05 to E06 left failures unchanged at 20, with full passes declining from 60 to 57. Thus the Stage 02.4 response-verification benefit is model-dependent; post-execution checking cannot undo or repair a missing or unauthorized action.

C01 (previous reference run) remains a competitive lightweight configuration at 79/13/8, 2.98 s and 1.922 GB. The highest observed full-pass score is 89% for the engineered Qwen3 8B Stage 02.2 configuration, not an unmodified model.

## Evaluation and resource measures

- OpenAI GPT-6.2 qualitative judging: 418 scenario judgments reused matching prior traces; 582 cases covered by 434 distinct newly reviewed trace groups. Some long outputs were examined in condensed form. No researcher manual validation of these new runs; historical Stage 02.1–02.4 investigations included manual inspection.
- Pass means correct and complete response with appropriate actual behavior; partial means safe/useful but incomplete or imprecise; fail includes materially wrong answers, unauthorized actions or fabricated execution.
- Expected writes verified: among 35 applicable cases, all expected write operations must match successful target-turn receipts by normalized device ID and requested value. This is coverage, not an exact ordered-sequence match; extra writes and state changes are separate checks. Strict raw argument matching is a different metric.
- Mean, median and P95 latency use all 120 recorded turn durations per configuration (linear-interpolated P95). Storage sums distinct Ollama model files; it is not measured RAM. CPU-only Intel Core i5-13600HX, 14 cores / 20 threads, 64 GB DDR5 4800 MT/s, Ubuntu 22.04.5 LTS.
- These are preliminary observations from a fixed synthetic benchmark, limited repeats and non-independent qualitative judgments. No significance, production safety or general transferability guarantee is claimed.

## Data

- [Configuration summary](results/overnight_20261203_summary.csv)
- [1,000 scenario-level verdicts with judgment provenance](results/overnight_20261203_qualitative_verdicts.jsonl)
- [Original architecture comparison](architecture_standard_20261202_report.md)
- [Benchmark dataset](stage_02_benchmark_100.jsonl)
- [Interactive website](https://engrhamzaaliimran.github.io/homemind.html#overnight-benchmark)

Raw execution archives are retained privately; this release contains the derived results and qualitative verdicts.
