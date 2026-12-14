# Raspberry Pi 5 edge deployment — 10–14 December 2026

A limited model subset of the original 100-scenario architecture campaign was evaluated on a Raspberry Pi 5 (4 GB RAM, ARM Cortex-A76, four CPU threads, CPU-only Ollama inference). The same synthetic benchmark covers 100 scenarios and 120 conversational turns per configuration. Only latency and deployment completion are compared; no new qualitative evaluation was performed.

| ID | Mind / secondary model | Workstation mean / median / P95 (s) | Pi mean / median / P95 (s) | Mean ratio |
|---|---|---:|---:|---:|
| A01 | 1.7B / none | 2.329 / 2.127 / 4.001 | 12.36 / 10.90 / 22.09 | 5.31× |
| B01 | 1.7B / 1.7B extractor | 3.733 / 3.290 / 8.299 | 17.37 / 14.79 / 36.11 | 4.65× |
| C01 | 1.7B / 0.6B extractor | 2.978 / 2.769 / 5.778 | 46.23 / 47.63 / 71.96 | 15.52× |
| D01 | 1.7B / 1.7B validator | 4.732 / 4.466 / 7.881 | 23.37 / 21.94 / 43.05 | 4.94× |

The four successful configurations completed 400/400 scenarios and 480 turns. The original C01 attempt completed 4/100; after restricting Ollama to one loaded model and one parallel request (OLLAMA_MAX_LOADED_MODELS=1, OLLAMA_NUM_PARALLEL=1), the repeat completed 100/100. Only the successful repeat contributes to the C01 latency statistics. Its wall time was 5552.122 s (92.54 min).

C01 is 20.2% faster than B01 on the workstation but 2.66× slower on the Pi. Unlike B01 and D01, C01 uses two distinct model files. Sequential residency and model switching are plausible contributors to the increased latency; loading time and peak RAM were not measured separately, and the deployment settings differ. The measurements do not isolate hardware or prove causality. They describe single runs, not statistical equivalence or comparative qualitative performance.

## Data

- [turn_latency.csv](turn_latency.csv): the actual 480 recorded turn-level elapsed_seconds values from the uploaded Raspberry Pi run records, indexed by architecture, scenario ID and zero-based turn index.
- [latency_summary.csv](latency_summary.csv): aggregate comparison with the archived workstation measurements.
- [original_status.tsv](original_status.tsv) and [single_resident_status.tsv](single_resident_status.tsv): original runner status outputs. Note that status "ok" reflects process termination, not scenario completion; the original C01 result is incomplete.
- [source_trace_sha256.txt](source_trace_sha256.txt): hashes of the original input JSONL traces used for the timing export. The full original JSONL traces and source snapshots are not included in this initial timing-data commit.
- [Workstation campaign](../architecture_standard_20261201T152138Z/) · [Architecture summary](../../architecture_standard_20261202_summary.csv)

Timing definition: elapsed end-to-end response time including tool execution and verification where applicable; not isolated token generation. Mean, median and linearly interpolated P95 are computed across all 120 turns. Model files are Qwen3 1.7B (1.4 GB) and 0.6B (522 MB). Temperature 0, reasoning disabled, 200-token Mind/correction/validator budget and 400-token extractor budget. The dataset SHA-256 is b6386dac519bf1b94319ad3d90c6a3effa86dc3d9ead51db2fac43e01b79ec76.
