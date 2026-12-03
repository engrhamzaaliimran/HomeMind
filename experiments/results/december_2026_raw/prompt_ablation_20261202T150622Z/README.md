# Controlled prompt ablation — 2 December 2026

Four runs; 400 scenarios; 480 turns. See the [common field guide](../README.md).

| ID | Mind | Stage 02.2 safeguards |
| --- | --- | --- |
| P01_OFF | Qwen3 1.7B | Removed |
| P01_ON | Qwen3 1.7B | Retained (A01 repeat) |
| P03_OFF | Qwen3 8B | Removed |
| P03_ON | Qwen3 8B | Retained (A03 repeat) |

Only the four Stage 02.2 execution-honesty rules are removed in OFF. Stage 02.1 prompting and tool infrastructure remain. No Extractor or post-execution Verifier. Read the system prompt and patch to see the exact changes; inspect the original JSONL for actual execution. Matching ON traces reuse prior judgments, not an independent judging replication.

When the raw files are uploaded, validate and rerun from this directory:

```bash
python runner.py --source ../architecture_standard_20261201T152138Z/A01/source --check-only
python runner.py --source ../architecture_standard_20261201T152138Z/A01/source --out /tmp/gharmind_prompt_repeat
```

[Published report](../../../overnight_20261203_report.md).
