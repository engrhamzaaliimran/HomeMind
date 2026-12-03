# GharMind — December 2026 raw-data guide

This directory documents the three benchmark campaigns from 1–3 December 2026, using the same 100 unique simulated smart-home scenarios (generated with ChatGPT; exact generator model unconfirmed). There are 29 configuration runs, 2,900 scenario evaluations and 3,480 user turns.

| Campaign | Configurations | Scenarios | Turns |
| --- | ---: | ---: | ---: |
| [Standard architecture comparison](architecture_standard_20261201T152138Z/) | 19 | 1,900 | 2,280 |
| [Prompt ablation](prompt_ablation_20261202T150622Z/) | 4 | 400 | 480 |
| [Cross-model transfer](cross_model_20261202T182634Z/) | 6 | 600 | 720 |

The following describes the raw release layout. At the time this guide was first committed, the raw files had been packaged separately and were awaiting upload.

## File structure and reading guide

Each campaign has `manifest.json` (configuration matrix, budgets and source/dataset SHA-256 hashes), `status.tsv` (completion status and elapsed wall seconds), `ollama_models.txt` (recorded model IDs and file sizes), and `runner.py` (exact executed campaign script). Each configuration folder contains:

| File | Meaning |
| --- | --- |
| `results.jsonl` | One JSON record per scenario, including every turn, actual tool traces, device states, timings, responses and runtime verification. |
| `configuration.json` | Exact configuration and relevant hash fingerprints. |
| `summary.json` | Runner-generated deterministic checks and completion/verification totals, not qualitative full-pass counts. |
| `annotations.csv` | Turn-level export; blank annotation columns are not verdicts. |
| `run.log` | Scenario completion/timing log. Completion is not correctness. |
| `source/` | Per-run Python source and benchmark snapshot. |
| `system_prompt.txt`, `source_patch.diff` | Explicit prompts and patches in the prompt-ablation and cross-model archives; architecture prompts are in the source files. |

To inspect an individual scenario from this directory:

```python
import json
from pathlib import Path
p = Path("architecture_standard_20261201T152138Z/C01/results.jsonl")
rows = [json.loads(line) for line in p.read_text().splitlines()]
case = next(r for r in rows if r["id"] == "HM092")
turn = case["turns"][case["target_turn_index"]]
for key in ("user", "final_response", "tool_calls", "tool_results",
            "state_before", "state_after", "claim_verification"):
    print(key, json.dumps(turn[key], indent=2, ensure_ascii=False))
print("checks", case["checks"])
```

`initial_state` and `expected` specify the scenario's starting state and expected target behavior. `target_turn_index` is zero-based; `turns` includes the context-setting turns. Inspect actual tool results and state changes rather than textual representations of tool calls. `agent_messages` and `claim_verification` contain experimental output, not instructions to execute.

## Distinguish the metrics

- `required_calls_pass` and `expected_write_results_pass` are original strict runner checks; the follow-up report's normalized expected-write coverage is a separate calculation.
- `expected_final_state_fields_pass` and `no_unrequested_state_mutations_pass` check actual state. Null means not applicable or unavailable, not failure.
- `claim_verification.decision` records runtime acceptance, revision, fallback or skip. It does not establish task correctness.
- The separate saved GPT-6.2 qualitative files belong under `qualitative/`. Join their `configuration` and `scenario` fields to the configuration folder and scenario `id`. The architecture file includes evidence excerpts and dataset judge notes, not independent per-case reviewer rationales. The overnight file records judgment provenance. All December judgments lack researcher manual validation; earlier Stage 02.1–02.4 investigations included manual inspection. Some long outputs were reviewed in condensed form.

## Reproduction and integrity

The prepared raw release preserves original text files byte-for-byte, excluding compiled Python caches that can contain local paths. README files and SHA-256 checksums are additional documentation. Once the files are uploaded, run `sha256sum -c SHA256SUMS` here to check integrity.

Use the verified frozen baseline `architecture_standard_20261201T152138Z/A01/source/` as the runner's `--source`. Choose a new `--out` directory outside the recorded results. A compatible Python/LangChain/Ollama installation and the listed models are needed; package versions and peak RAM are not established by these three archives. All tests are simulated.

Reports: [Architecture comparison](../../architecture_standard_20261202_report.md) · [Follow-up experiments](../../overnight_20261203_report.md) · [Interactive website](https://engrhamzaaliimran.github.io/homemind.html).
