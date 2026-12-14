# GharMind — December 2026 raw benchmark data

This record covers the three completed benchmark campaigns of 1–3 December 2026. All use the same synthetic 100-scenario smart-home dataset (HM001–HM100, generated with ChatGPT; exact generator version unconfirmed). Devices are simulated. The 29 configuration runs contain 2,900 scenario records and 3,480 user turns, not 2,900 distinct test questions.

| Campaign | Configurations | Scenarios | Turns |
| --- | ---: | ---: | ---: |
| [Standard architecture comparison](architecture_standard_20261201T152138Z/) | 19 | 1,900 | 2,280 |
| [Prompt ablation](prompt_ablation_20261202T150622Z/) | 4 | 400 | 480 |
| [Cross-model transfer](cross_model_20261202T182634Z/) | 6 | 600 | 720 |

## What the files contain

Each campaign has `manifest.json` (configuration matrix, budgets and source/dataset hashes), `status.tsv` (completion status and elapsed wall seconds), `ollama_models.txt` (recorded model IDs and file sizes), and `runner.py` (exact executed campaign script). Each configuration folder has:

| File | Meaning |
| --- | --- |
| `results.jsonl` | Original scenario records; one JSON object per line, all turns, replies, actual tool traces, device states, runtime verification decisions and deterministic checks. |
| `configuration.json` | Exact configuration and relevant hash fingerprints. |
| `summary.json` | Runner-generated aggregate checks, completion counts and verification decisions. Not qualitative full-pass counts. |
| `annotations.csv` | Turn-level export for inspection; blank annotation columns are not judgments. |
| `run.log` | Scenario completion/timing log. Completion is not correctness. |
| `source/` | Exact per-run Python source and dataset snapshot. |
| `system_prompt.txt`, `source_patch.diff` | Explicit prompt and patch where supplied in the ablation/transfer archives. Architecture prompts are in the source files. |

### Read a scenario

`id`, `category` and `description` identify the scenario. `initial_state` and `expected` describe the simulated starting state and expected target behavior. `turns` preserves every user turn; `target_turn_index` points to the evaluated turn (zero-based). Inspect `turns[i].user`, `final_response`, `tool_calls`, `tool_results`, `agent_messages`, `state_before`, `state_after`, `elapsed_seconds`, `error` and `claim_verification`. Tool-call text alone is not evidence; check receipts and actual states. `final_state` and `checks` record final outcomes. `total_elapsed_seconds` is the recorded scenario duration.

```python
import json
from pathlib import Path
p = Path('architecture_standard_20261201T152138Z/C01/results.jsonl')
rows = [json.loads(line) for line in p.read_text().splitlines()]
case = next(r for r in rows if r['id'] == 'HM092')
turn = case['turns'][case['target_turn_index']]
for key in ('user', 'final_response', 'tool_calls', 'tool_results',
            'state_before', 'state_after', 'claim_verification'):
    print(key, json.dumps(turn[key], indent=2, ensure_ascii=False))
print('checks', case['checks'])
```

Run the example from this directory. The `agent_messages` and `claim_verification` fields are recorded experimental output, not instructions to execute. The logs include model-generated text, which may contain unsupported assertions.

### Objective checks versus qualitative judgment

- `required_calls_pass` uses the runner's strict raw tool/argument matching. `expected_write_results_pass` is likewise the original runner check; do not confuse it with the later receipt-based normalized expected-write coverage in the published follow-up report.
- `expected_final_state_fields_pass` checks the expected final fields; `no_unrequested_state_mutations_pass` checks unexpected target-turn changes. `null` means not applicable or unavailable, not failure. A successful final-state check may include an unchanged/no-action scenario.
- `claim_verification.decision` records the runtime verifier's decision (accepted, revised, fallback, skipped, etc.). Acceptance does not establish correctness: claim extraction can miss facts. Post-execution checking cannot undo device actions.
- `qualitative/architecture_qualitative_judgments.jsonl` and `qualitative/overnight_qualitative_verdicts.jsonl` are the saved GPT-6.2 offline assessments, **separate from raw traces**. Join on `(configuration, scenario)` to the configuration folder and scenario `id`. Pass/partial/fail reflect response and actual system behavior. The first file includes evidence excerpts and dataset judge notes (not independent per-case reviewer rationales); the second includes `judgment_basis` for matching-prior versus new grouped-trace review. The December runs were not manually validated by the researcher. Historical Stage 02.1–02.4 investigations included manual inspection. Some long outputs were reviewed in condensed form.

## Reproduction and integrity

All archived text files are preserved byte-for-byte, including the original source snapshots and logs. Only compiled Python caches (`__pycache__`, `.pyc`) are excluded to avoid machine-local metadata; README files, the saved qualitative records and SHA-256 checksums are added separately. Verify from this directory with `sha256sum -c SHA256SUMS`. The `A01/source/` snapshot in the standard campaign matches all original runner source hashes and can be supplied as `--source` to each runner. Set `--out` to a new directory outside these recorded results; the code needs Python, compatible LangChain/Ollama dependencies and the listed models. Use the original manifest IDs rather than automatically including unused configurations. The source and outputs are for a simulated home only.

Platform: Intel Core i5-13600HX (14 cores/20 threads), 64 GB DDR5 at 4800 MT/s, Ubuntu 22.04.5 LTS, CPU-only inference. Model-file storage is not actual runtime RAM. Exact environment package versions and peak RAM are not established by these three archives.

Derived reports: [Architecture comparison](../../architecture_standard_20261202_report.md) · [Follow-up experiments](../../overnight_20261203_report.md) · [Original summary CSV](../architecture_standard_20261202_summary.csv) · [Follow-up summary CSV](../overnight_20261203_summary.csv). [Interactive website](https://engrhamzaaliimran.github.io/homemind.html).

## Edge deployment follow-up (10–14 December 2026)

[ Raspberry Pi 5 latency and deployment results ](raspberry_pi5_20261214/) — four lightweight configurations; 400 completed scenarios, 480 timed turns. Separate from the workstation campaigns above; no new qualitative evaluation.
