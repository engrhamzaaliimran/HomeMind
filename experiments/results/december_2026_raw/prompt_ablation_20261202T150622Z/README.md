# Controlled prompt ablation — 2 December 2026

Four runs; 400 scenarios; 480 turns. See [field guide](../README.md).

| ID | Mind | Stage 02.2 safeguards |
| --- | --- | --- |
| P01_OFF | Qwen3 1.7B | Removed |
| P01_ON | Qwen3 1.7B | Retained (A01 repeat) |
| P03_OFF | Qwen3 8B | Removed |
| P03_ON | Qwen3 8B | Retained (A03 repeat) |

Only the four Stage 02.2 execution-honesty rules are removed in OFF; the Stage 02.1 prompt and tool infrastructure are retained. All use a 200-token Mind budget, temperature 0, configured reasoning disabled and five-turn history. No Extractor or post-execution Verifier. `system_prompt.txt` and `source_patch.diff` show the exact changes; the original logs and source snapshots are retained.

From this directory, validate and rerun using the frozen baseline (new output directory):

```bash
python runner.py --source ../architecture_standard_20261201T152138Z/A01/source --check-only
python runner.py --source ../architecture_standard_20261201T152138Z/A01/source --out /tmp/gharmind_prompt_repeat
```

The offline verdicts are in `../qualitative/overnight_qualitative_verdicts.jsonl` (filter P IDs). Matching ON traces reuse prior judgments; not independent judge replication. [Published report](../../../overnight_20261203_report.md).
