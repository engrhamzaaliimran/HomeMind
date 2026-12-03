# Standard architecture comparison — 1–2 December 2026

19 configurations; 1,900 scenarios; 2,280 turns. See the [common field guide](../README.md).

- A01/A03/A04/A05: single-LLM GharMind Stage 02.2-style, Mind 1.7B/8B/14B/30B, no post-execution response verifier.
- B01/B03/B04/B05: same-model hybrid, with Python verification.
- C01/C03/C04/C05: Mind 1.7B/8B/14B/30B, 0.6B Extractor; C07/C08/C09: Mind 8B/14B/30B, 1.7B Extractor. C01 is the Stage 02.4 reference.
- D01/D03/D04/D05: 1.7B Mind, LLM-only response validator 1.7B/8B/14B/30B, one revision without deterministic recheck.

Use the actual manifest IDs: 4B was excluded. Mind/correction/validator budgets are 200 tokens, Extractor 400; temperature 0, reasoning disabled in configuration. Inspect each configuration's JSONL, summary and source. Qualitative verdicts are separate.

When the raw files are uploaded, reproduce from this directory into a fresh output directory:

```bash
python runner.py --source A01/source --out /tmp/gharmind_architecture_repeat --ids A01 A03 A04 A05 B01 B03 B04 B05 C01 C03 C04 C05 C07 C08 C09 D01 D03 D04 D05 --validator-budget 200
```

[Published report](../../../architecture_standard_20261202_report.md).
