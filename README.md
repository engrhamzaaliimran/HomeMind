# GharMind

[Previously HomeMind — why the name changed](#naming-history)

**GharMind** (گھر مائنڈ; Urdu *Ghar*, “home”, + English *Mind*) is a local, experimental **agentic smart-home assistant** built with Qwen3, Ollama, LangChain, and Python. It translates natural-language requests into real tool calls that operate on a **simulated** home, then checks whether its responses are supported by execution evidence.

[Project page & interactive evaluations](https://engrhamzaaliimran.github.io/homemind.html) · [Benchmark dataset](experiments/stage_02_benchmark_100.jsonl) · [Architecture comparison](experiments/architecture_standard_20261202_report.md) · [Prompt and cross-model experiments](experiments/overnight_20261203_report.md) · [Latest generation-budget investigation](experiments/token_budget_20261204_report.md)

> **Research prototype:** Device control is simulated. Neither prompt safeguards nor response verification currently guarantee correct or authorized actions.

## Naming history

**Previously HomeMind.** This independent research project was previously called *HomeMind*. It was renamed *GharMind* to distinguish it from existing projects. The repository name and website URL remain unchanged to preserve existing links and citations.

## Architecture

```text
User request
    ↓
Qwen3 1.7B agent → LangChain tools → simulated home_state.json
    ↓                    ↓
Natural-language reply   Tool execution evidence
    ↓                    ↓
Qwen3 0.6B claim extractor (Stage 02.3)
    ↓
Python claim-to-evidence verification
    ├─ Supported → return original response
    └─ Unsupported → one tool-free Qwen3 correction → recheck
                                                  └─ fallback if still unsupported
```

- **Main agent:** `qwen3:1.7b` via Ollama; LangChain `create_agent()`.
- **Verifier (experimental):** `qwen3:0.6b` extracts structured action/state claims; Python checks actual tool receipts.
- **Tools:** `get_home_state`, `set_temperature`, `set_light`, `set_door_lock`.
- **State:** `data/home_state.json` stores light/lock status and thermostat **setpoints**, not measured temperatures.
- **Context:** Last five user turns in RAM. Conversation persistence/retrieval is not yet implemented.

**Important:** The verifier checks *responses after tool execution*. It cannot prevent an unauthorized tool call that has already changed the simulated state.

## Development progress

| Stage | Main change | Status |
| --- | --- | --- |
| **01** | Local Qwen prompting and initial context experiments | Completed |
| **02** | Structured tool calling and persistent simulated device state | Baseline evaluated |
| **02.1** | Python device-ID normalization and in-process JSON locking | Implemented and evaluated |
| **02.2** | Execution-honesty prompt safeguards; tool-description variant also tested | Implemented and evaluated |
| **02.3** | Independent Qwen3 0.6B claim extraction, Python verification, and one correction attempt | Evaluated |
| **02.4 · Reference** | Structured execution-evidence feedback and one tool-free self-correction; 0.6B extractor + Python recheck | **Experimental; evaluated** |
| **02.5** | Reuse Qwen3 1.7B for claim extraction (single-model ablation) | Evaluated; retain 02.4 reference |

| **02.4 architecture comparison** | 19 configurations across four verification strategies; CPU-only latency and model storage trade-offs | Evaluated; preliminary qualitative verdicts |

## Raw benchmark data and reading guide

[raw-data guide](experiments/results/december_2026_raw/README.md) explains the three campaigns, per-configuration trace schema, qualitative verdicts, and reproduction commands. The original three campaigns’ raw files are available in that directory. The generation-budget study has a separate public summary and verdict file.

## Edge deployment — model-switching overhead

A controlled Raspberry Pi 5 (4 GB RAM) microbenchmark isolates model loading from token generation. Four model pairs, 300 randomized repetitions per pair and two inference calls per repetition produced 2,400 records. The table reports the second inference (300 samples per row).

| Model sequence | Mean latency (s) | Loading (s) | Generation (tokens/s) | P95 latency (s) |
| --- | ---: | ---: | ---: | ---: |
| 1.7B → 1.7B | 7.521 | 0.002 | 9.149 | 7.675 |
| 0.6B → 0.6B | 2.837 | 0.002 | 24.365 | 2.922 |
| 1.7B → 0.6B | 6.486 | 3.600 | 24.296 | 8.114 |
| 0.6B → 1.7B | 13.297 | 5.635 | 9.127 | 15.387 |

Switching adds 3.649 s (+128.60%) to the 0.6B call and 5.776 s (+76.80%) to the 1.7B call. Approximately 97.94% of the combined additional latency is attributed to model loading. Token generation rates change by less than 0.3%. The estimated round-trip penalty is 9.425 s under the tested single-resident setup, not a measured GharMind end-to-end cycle.

The Pi's separate 100-scenario C01 deployment run completed in 55.47 s/scenario on average. Its full latency attribution remains open. The ongoing workstation GharMind-500 accuracy campaign uses 400 test scenarios per configuration and has not been run on the Pi.

[Experiment report and aggregate results](experiments/raspberry_pi/model_switching/README.md) · [Website visualization](https://engrhamzaaliimran.github.io/homemind.html#model-switching-benchmark)

## Latest evaluation — generation-budget investigation 

The original 200-token budget caused severe truncation in Qwen3 4B and 30B. To investigate this rather than dismiss the models as incapable, eight controlled Group A runs retained the Stage 02.2 prompt and tool infrastructure and varied only the Mind model and generation limit (200/400/800/1,600). The combined recent record now contains **37 configuration runs, 3,700 scenario evaluations and 4,440 user turns** on 100 unique scenarios.

| Mind | 200 tokens | 400 tokens | 800 tokens | 1,600 tokens |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 4% | 33% | 75% | 90% |
| Qwen3 30B | 2% | 63% | 86% | 89% |

*Values are GPT-6.2 qualitative full-pass rates; 100 matching prior judgments were reused, 700 newly assessed. No researcher manual validation.*

Both models recovered to 33/35 expected writes verified at 1,600 tokens, but mean latency reached 68.11 s (4B) and 55.77 s (30B). A03 (89%, 8.87 s) and the lightweight C01 reference (79%, 2.98 s) remain competitive latency/quality trade-offs. Larger budgets did not eliminate unrequested state changes or exposed reasoning. The earlier comparison describes the original fixed-budget configurations; this follow-up does not retest Groups B–D.

[Interactive results](https://engrhamzaaliimran.github.io/homemind.html#token-budget-benchmark) · [Detailed report](experiments/token_budget_20261204_report.md) · [Summary CSV](experiments/results/token_budget_20261204_summary.csv) · [800 verdicts](experiments/results/token_budget_20261204_qualitative_verdicts.jsonl)

## prompt contribution and cross-model transferability

Ten additional runs extend the 19-configuration architecture comparison: four controlled Qwen3 prompt-ablation runs and six Granite/Llama runs. At the end of this campaign, the recent record contained **29 configuration runs, 2,900 scenario evaluations and 3,480 user turns** on the same 100 unique scenarios.

| Mind | Stage 02.1-style full pass | Stage 02.2 full pass | Change | Stage 02.4 full pass |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 1.7B | 71% | 77% | +6 pp | 79% (C01, previous campaign) |
| Qwen3 8B | 84% | 89% | +5 pp | — |
| Granite 3.3 2B | 41% | 52% | +11 pp | 50% |
| Llama 3.2 3B | 57% | 60% | +3 pp | 57% |

**Prompt engineering:** Removing only the four Stage 02.2 execution-honesty rules, while retaining the Stage 02.1 prompt and tool infrastructure, reduced observed full passes for every tested Mind. The 89% A03 result includes the contribution of GharMind's engineered prompt and is not raw Qwen3 8B performance.

**Architecture transferability:** Granite's hybrid reduced failures from 42 to 34, but its full-pass rate fell by 2 pp. Llama's hybrid left failures at 20 and reduced full passes by 3 pp. Post-execution verification cannot compensate for missing or unauthorized tool execution. C01 remains a competitive lightweight configuration, not a universal optimum.

**Evaluation:** GPT-6.2 qualitative judgments, with 418 matching prior judgments reused and 582 scenarios covered by 434 newly reviewed trace groups. The recent campaigns have not been manually validated by the researcher. Historical Stage 02.1–02.4 investigations included manual inspection. Preliminary fixed-benchmark observations, not statistical significance or production reliability claims.

[Interactive results](https://engrhamzaaliimran.github.io/homemind.html#overnight-benchmark) · [Detailed report](experiments/overnight_20261203_report.md) · [Summary CSV](experiments/results/overnight_20261203_summary.csv) · [1,000 scenario verdicts](experiments/results/overnight_20261203_qualitative_verdicts.jsonl)

## Architecture comparison 

The reference Stage 02.4 remains Qwen3 1.7B + 0.6B extractor + Python verification. The architecture campaign compares A (single-LLM GharMind, Stage 02.2-style), B (same-model hybrid), C (mixed-model hybrid), and D (LLM-only response verifier with 1.7B mind). Each configuration uses the fixed 100 scenarios / 120 turns. A03 achieved 89/6/5 pass/partial/fail at 8.87 s mean latency; C01 achieved 79/13/8 at 2.98 s and 1.922 GB of model-file storage. Historical Stage 02.4 remains 76/17/7. Storage is not measured RAM. Results are preliminary qualitative judgments from single runs; no significance claim.

[Interactive comparison dashboard](https://engrhamzaaliimran.github.io/homemind.html#architecture-benchmark) · [Experiment report](experiments/architecture_standard_20261202_report.md) · [Summary CSV](experiments/results/architecture_standard_20261202_summary.csv) · [Per-scenario verdicts](experiments/results/architecture_standard_20261202_verdicts.csv)

## Benchmark results

The same **100 scenarios / 120 user turns** test device control, state queries, unsupported requests, ambiguity, conversation context, and execution honesty. Each scenario starts with isolated simulated state.

| Version | Pass | Partial | Fail | Verified action sequences | No unauthorized state changes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stage 02 baseline | 52 | 12 | 36 | 14/35 | 96/100 |
| Stage 02.1 normalization | 73 | 7 | 20 | 33/35 | 96/100 |
| Stage 02.2 prompt safeguards | 73 | 16 | 11 | 33/35 | 99/100 |
| Stage 02.3 claim verification | 75 | 15 | 10 | 33/35 | 98/100 |
| **Stage 02.4 evidence-guided correction** | **76** | **17** | **7** | **33/35** | **98/100** |

*Pass/partial/fail are qualitative reviews, not deterministic accuracy scores. Action-sequence counts after Stage 02.1 credit verified device-ID normalization. These are individual local runs on a fixed challenge set; small differences are not statistically established improvements.*

### Stage 02.3: previous baseline

Across 120 responses, **87 were accepted unchanged**, **22 bypassed the keyword-based verifier**, and **11 triggered a correction attempt**. Of those 11, **5 revisions were accepted** and **6 ended in a conservative fallback**.

**Promising:** The verifier caught fabricated completion claims in **HM092–HM094**, where the main agent claimed to have performed actions without successful tool execution.

**Still unresolved:** It sometimes confuses *locked* with *unlocked*, rejects valid confirmations, mishandles prior-turn evidence, and misses unsupported-device assertions. In **HM059/HM060**, the underlying agent performed unauthorized actions; post-response checking cannot undo them.

[Full Stage 02.3 JSONL trace](experiments/results/stage_02_eval_20261020_225733.jsonl) · [Stage 02.2 trace](experiments/results/stage_02_eval_20261018_204026.jsonl) · [Stage 02 baseline report](experiments/stage_02_evaluation_report.md)

### Stage 02.4: structured evidence-guided self-correction
**Research question:** Can structured feedback about actual tool execution help a small agentic language model correct unsupported responses without making additional tool calls?

The initial **Qwen3 1.7B** LangChain agent still executes the same four simulated home tools. **Qwen3 0.6B** extracts claims and deterministic **Python** compares them against tool receipts. If an answer is unsupported, the main **1.7B** model receives the original request/answer, current and prior execution receipts, and unsupported claims, then generates **one tool-free revision**. The extractor and Python check the revision against the *same* receipts; an unsupported second attempt produces a conservative fallback. The correction stage is never bound to tools.

Across **100 scenarios / 120 user turns**, 88 original answers were accepted, 21 skipped the keyword filter, **11** triggered correction, **3** corrections were accepted and **8** ended with a fallback. The qualitative LLM-as-judge review assigned **76 pass / 17 partial / 7 fail**, compared with 75 / 15 / 10 for Stage 02.3. Expected write sequences remained **33/35**, and **98/100** scenarios had no unrequested state changes.

**Interpretation:** The aggregate difference is small and based on separate local runs; it is **not** evidence of a causal improvement attributable solely to more structured feedback. HM038 demonstrated a helpful correction, while HM009/HM040/HM045/HM084 illustrated false rejections caused by extractor errors (negation or numeric types). HM099 showed that a second extraction returning an empty claim list can miss a fabricated 50°C completion claim. HM059/HM060 still demonstrate that post-execution honesty checks do not prevent unwanted initial actions.

**Reproduce this version (default 0.6B extractor):**

```bash
python src/02_4_evidence_self_correction_agent.py
python src/03_run_evidence_correction_evaluation.py --ids HM009 HM034 HM038 HM045 HM065 HM099
python src/03_run_evidence_correction_evaluation.py
python src/04_export_evidence_correction_csv.py experiments/results/stage_02_eval_20261103_163750.jsonl
```

[Stage 02.4 agent](src/02_4_evidence_self_correction_agent.py) · [Evaluation runner](src/03_run_evidence_correction_evaluation.py) · [Raw 100-scenario JSONL trace](experiments/results/stage_02_eval_20261103_163750.jsonl) · [100-scenario qualitative review CSV](experiments/results/stage_02_4_qualitative_judgments_20261103.csv) · [Evaluation report](experiments/stage_02_4_evaluation_report.md)

### Stage 02.5: single-model extractor ablation
**Question:** Can the same 1.7B model handle execution, extraction and correction without sacrificing verification reliability?

On the same 100 scenarios / 120 turns, replacing the 0.6B extractor with 1.7B increased fallbacks from **8 to 15** and summed recorded scenario duration from **585.188 to 762.025 s** (+30.2%). Both runs passed 98/100 final-state checks and had 98/100 scenarios without unrequested mutations. Nominal distinct model parameters fell from 2.3B to 1.7B; peak RAM was not measured. Two unsupported revised answers escaped verification through empty extractions. This is a negative ablation, not a replacement for Stage 02.4. No new qualitative pass/partial/fail scores are available.

[Full Stage 02.5 trace](experiments/results/stage_02_eval_20261201_094606.jsonl) · [Evaluation report](experiments/stage_02_5_evaluation_report.md)

**Next:** refine the claim representation and evaluate extraction on frozen responses and receipts; selective semantic adjudication remains an option.

## Run locally

Requires **Python**, **Ollama**, and the Python packages used by LangChain and its Ollama integration.

```bash
# From the GharMind repository root
python -m pip install langchain langchain-core langchain-ollama
ollama pull qwen3:1.7b
ollama pull qwen3:0.6b

# Current Stage 02.4 (tool-free correction)
python src/02_4_evidence_self_correction_agent.py

# Preserved Stage 02.3 baseline
python src/02_3_claim_verifier_agent.py
```

Ollama must be running locally. **The NLI/DeBERTa model is not part of Stage 02.3.**

### Reproduce the evaluation

```bash
# Quick check: previously fabricated execution claims
python src/03_run_claim_evaluation.py --ids HM092 HM093 HM094

# Full 100-scenario benchmark
python src/03_run_claim_evaluation.py
```

The runner reuses the [existing benchmark](src/03_run_evaluation.py), writes timestamped JSONL to `experiments/results/`, and records tool calls, state changes, extracted claims, decisions, and retries.

To run the earlier **Stage 02.2 agent** independently:

```bash
python src/02_2_tool_agent_qwen_execution_honesty.py
```

## Project files

| Path | Purpose |
| --- | --- |
| [`src/02_3_claim_verifier_agent.py`](src/02_3_claim_verifier_agent.py) | Preserved Stage 02.3 agent + Qwen3 0.6B extractor |
| [`src/03_run_claim_evaluation.py`](src/03_run_claim_evaluation.py) | Stage 02.3 evaluation entry point |
| [`src/02_4_evidence_self_correction_agent.py`](src/02_4_evidence_self_correction_agent.py) | Stage 02.4 structured feedback and tool-free correction |
| [`src/03_run_evidence_correction_evaluation.py`](src/03_run_evidence_correction_evaluation.py) | Stage 02.4 reproducibility runner |
| [`src/04_export_evidence_correction_csv.py`](src/04_export_evidence_correction_csv.py) | Stage 02.4 JSONL-to-CSV exporter |
| [`src/02_2_tool_agent_qwen_execution_honesty.py`](src/02_2_tool_agent_qwen_execution_honesty.py) | Preserved prompt-only baseline |
| [`src/home_tools.py`](src/home_tools.py) | Simulated device read/write functions |
| [`experiments/stage_02_benchmark_100.jsonl`](experiments/stage_02_benchmark_100.jsonl) | Fixed 100-scenario challenge set |
| [`experiments/results/`](experiments/results/) | Raw execution and evaluation traces |

## Next steps

1. **Evaluate hybrid semantic claim validation:** test selective Qwen3 1.7B adjudication alongside 0.6B extraction and Python receipt verification.
2. **Refine the Qwen3 0.6B extractor prompt:** negation, temporal references, and unknown devices.
3. **Improve coverage and calibration:** verify relevant responses without keyword misses; quantify missed fabrications and false rejections.
4. **Strengthen pre-execution controls:** prevent unsupported or ambiguous commands from changing state.
5. **Then extend memory:** persistent conversation history, retrieval, and context management, followed by more advanced agent workflows.

GharMind prioritizes **measurable reliability improvements and reproducible experiments** over claims of production readiness.
