# Model-switching overhead on Raspberry Pi 5

## Research question

Does sequential loading of the Mind (Qwen3 1.7B) and Extractor (Qwen3 0.6B) account for the latency penalty observed in GharMind C01 on a memory-constrained device?

## Method

Raspberry Pi 5, 4 GB RAM, CPU-only Ollama, four threads, single-model residency and one parallel request. Four ordered model pairs, 300 randomized repetitions per pair, two inference calls per repetition (2,400 records reported by the local file count). The second prompt is identical across pairs; comparisons match the second model. Temperature 0, context 2,048, generation cap 64 tokens, thinking disabled, seed 42. The synthetic integer-list workload measures latency, not answer quality. See [configuration](20261214_155831_457281/configuration.json).

## Measured results

Mean (sample SD) wall time in seconds; remaining columns are means, except P95. Each row represents 300 second-stage calls.

| Test | Model sequence | Wall time (s) | Load (s) | Prompt (s) | Generation (s) | Tokens/s | P95 wall (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 | 1.7B → 1.7B | 7.521 ± 0.112 | 0.002 | 0.505 | 6.997 | 9.149 | 7.675 |
| R2 | 0.6B → 0.6B | 2.837 ± 0.045 | 0.002 | 0.193 | 2.627 | 24.365 | 2.922 |
| R3 | 1.7B → 0.6B | 6.486 ± 0.929 | 3.600 | 0.245 | 2.635 | 24.296 | 8.114 |
| R4 | 0.6B → 1.7B | 13.297 ± 1.242 | 5.635 | 0.640 | 7.015 | 9.127 | 15.387 |

Switching to 0.6B adds 3.649 s (+128.60%); switching to 1.7B adds 5.776 s (+76.80%). Additional measured loading times are 3.598 s and 5.633 s respectively. The sum of the two latency differences is 9.425 s, of which 9.231 s (97.94%) is loading. This is an estimated round-trip cost, not a separately measured complete GharMind cycle. Generation throughput changes by less than 0.3% in either direction. The resident 0.6B generates tokens approximately 2.66 times faster than resident 1.7B.

## Interpretation and limitations

Model loading dominates the additional latency for this controlled synthetic workload. The full single-resident C01 Pi run took 55.47 s per scenario (100 scenarios, 120 user turns); the number of switches and actual prompt and output lengths must be measured to attribute that end-to-end latency. The workstation's ongoing GharMind-500 campaign (400 test scenarios per configuration) is separate; it has not been run on the Pi. No accuracy or production reliability claim follows from this microbenchmark.

## Experimental records

- [Configuration](20261214_155831_457281/configuration.json)
- [Summary CSV](20261214_155831_457281/summary.csv) — means, sample SDs, medians and P95 for each metric, one row per model pair.
- [Switching overhead CSV](20261214_155831_457281/switching_overhead.csv) — matched contrasts and estimated round-trip cost.
- [Aggregate statistics](20261214_155831_457281/summary.json) — transcribed from terminal output, rounded to three decimals.
- Original runner and 2,400-record JSONL remain on the Pi pending upload; no synthetic raw measurements have been substituted.
