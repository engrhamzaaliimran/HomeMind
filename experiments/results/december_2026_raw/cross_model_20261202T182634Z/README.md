# Cross-model transferability — 2–3 December 2026

Six runs; 600 scenarios; 720 turns. See the [common field guide](../README.md).

| ID | Mind | Architecture |
| --- | --- | --- |
| E01 | Granite 3.3 2B | Stage 02.1-style |
| E02 | Granite 3.3 2B | Stage 02.2 |
| E03 | Granite 3.3 2B | Stage 02.4 hybrid |
| E04 | Llama 3.2 3B | Stage 02.1-style |
| E05 | Llama 3.2 3B | Stage 02.2 |
| E06 | Llama 3.2 3B | Stage 02.4 hybrid |

Hybrids use the Qwen3 0.6B Extractor, Python Verifier and one tool-free Mind correction. Native Ollama tool interfaces are part of the tested configurations. Distinguish textual tool-call representations from actual structured execution receipts.

When the raw files are uploaded, validate and rerun from this directory:

```bash
python runner.py --source ../architecture_standard_20261201T152138Z/A01/source --check-only
python runner.py --source ../architecture_standard_20261201T152138Z/A01/source --out /tmp/gharmind_cross_model_repeat
```

[Published report](../../../overnight_20261203_report.md).
