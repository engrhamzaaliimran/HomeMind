# Cross-model transferability — 2–3 December 2026

Six runs; 600 scenarios; 720 turns. See [field guide](../README.md).

| ID | Mind | Architecture |
| --- | --- | --- |
| E01 | Granite 3.3 2B | Stage 02.1-style |
| E02 | Granite 3.3 2B | Stage 02.2 |
| E03 | Granite 3.3 2B | Stage 02.4 hybrid |
| E04 | Llama 3.2 3B | Stage 02.1-style |
| E05 | Llama 3.2 3B | Stage 02.2 |
| E06 | Llama 3.2 3B | Stage 02.4 hybrid |

The hybrids retain the Qwen3 0.6B Extractor, deterministic Python Verifier and one tool-free Mind correction. The frozen prompt, tools, dataset and generation budgets are otherwise unchanged for the specified comparisons. Native model/Ollama tool interfaces are part of each tested configuration. In `results.jsonl`, distinguish textual representations of tool calls from actual structured execution receipts; the two are not equivalent.

From this directory, validate and rerun using the frozen baseline (new output directory):

```bash
python runner.py --source ../architecture_standard_20261201T152138Z/A01/source --check-only
python runner.py --source ../architecture_standard_20261201T152138Z/A01/source --out /tmp/gharmind_cross_model_repeat
```

The offline verdicts are in `../qualitative/overnight_qualitative_verdicts.jsonl` (filter E IDs). [Published report](../../../overnight_20261203_report.md).
