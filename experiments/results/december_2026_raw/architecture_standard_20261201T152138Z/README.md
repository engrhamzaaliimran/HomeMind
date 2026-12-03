# Standard architecture comparison — 1–2 December 2026

19 configurations; 1,900 scenarios; 2,280 turns. See [field guide](../README.md) for trace format, checks and judgment interpretation.

- A01/A03/A04/A05: single-LLM GharMind Stage 02.2-style (Mind 1.7B/8B/14B/30B); no post-execution response verifier.
- B01/B03/B04/B05: same-model hybrid (Mind and Extractor share the same model), Python Verifier.
- C01/C03/C04/C05: Mind 1.7B/8B/14B/30B with 0.6B Extractor; C07/C08/C09: Mind 8B/14B/30B with 1.7B Extractor. Python Verifier; C01 is the Stage 02.4 reference architecture.
- D01/D03/D04/D05: 1.7B Mind, LLM-only response validator 1.7B/8B/14B/30B; one revision without a deterministic recheck. Python execution tools remain.

Use `manifest.json` for the actual matrix: 4B is excluded from this recorded campaign. Original generation budgets: 200 Mind/correction/LLM validator tokens, 400 Extractor tokens, temperature 0, reasoning disabled in configuration. `configuration.json` records per-run settings. The 30B results reflect the fixed budget, not intrinsic model capability.

`A01/source/` is the verified frozen baseline. From this directory, rerun into a new output directory with:

```bash
python runner.py --source A01/source --out /tmp/gharmind_architecture_repeat --ids A01 A03 A04 A05 B01 B03 B04 B05 C01 C03 C04 C05 C07 C08 C09 D01 D03 D04 D05 --validator-budget 200
```

`results.jsonl` contains the original responses, tool receipts, states, timings and verifier decisions. Offline qualitative verdicts are in `../qualitative/architecture_qualitative_judgments.jsonl`; join configuration and scenario. [Published report](../../../architecture_standard_20261202_report.md).
