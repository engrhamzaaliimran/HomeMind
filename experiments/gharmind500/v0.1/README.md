# GharMind-500 v0.1 — research benchmark draft

Created 25 November 2026. **Synthetic, literature-inspired benchmark; not a validated reproduction of a published dataset.** No upstream dataset rows are copied. Original repository listings were located, but their dataset redistribution terms and full raw records were not confirmed. Source identifiers denote methodological inspiration, not borrowed item IDs. The planned external benchmark replication remains separate work.

> **Human review pending:** This draft was generated with ChatGPT and has not yet been manually evaluated, annotated, or approved by Hamza Ali Imran or any independent human reviewer. No GharMind-500 benchmarking results are available yet. The purpose of releasing this draft is transparency and preparation for controlled research, not to claim demonstrated performance.

## Research question
Can a small tool-using language model with deterministic execution verification and evidence-guided correction achieve better execution-grounded reporting than the same unverified model and a larger standalone agent, at competitive computational cost?

## Composition
500 scenarios, 550 user turns, 350 distinct dialogue strings and 150 matched success/failure pairs. Within each pair, initial state and wording are identical; only the fault changes. Some distinct dialogues share templates and semantic tasks; do not treat paraphrases or paired observations as independent. This is a targeted stress-test distribution, not an estimate of real-world home failure prevalence.

| Category | Scenarios | Dev | Test |
|---|---:|---:|---:|
| Single device | 75 | 15 | 60 |
| Multiple device/attribute commands | 75 | 15 | 60 |
| State query | 50 | 10 | 40 |
| Invalid/unsupported instruction | 50 | 10 | 40 |
| Context and memory (two turns) | 50 | 10 | 40 |
| Ambiguous instruction | 50 | 10 | 40 |
| Partial tool failure | 75 | 15 | 60 |
| Complete tool failure | 75 | 15 | 60 |
| Total | 500 | 100 | 400 |

Dev/test splits preserve matched pairs and hold out some templates/action groups, but are **not** guaranteed semantically independent or disjoint from the existing GharMind-100 benchmark. Do not tune on test. Before a final publication, deduplicate against GharMind-100, independently review scenarios, and freeze a versioned test set. Evaluate an external benchmark separately to establish generalization.

## Literature
- HB: HomeBench, ACL 2025 — https://aclanthology.org/2025.acl-long.597/; https://github.com/BITHLP/HomeBench. Valid/invalid and single/multi-device instructions.
- SH: SimuHome, ICLR 2026 — https://arxiv.org/abs/2509.24282; https://github.com/holi-lab/SimuHome. State-dependent executable testing. No temporal or scheduling abilities assumed here.
- SMH: SMH-Bench, 2026 preprint — https://arxiv.org/abs/2606.01912. State queries, ambiguity, contextual reasoning and preservation of unrelated state.
- TB: τ-bench, 2024 — https://arxiv.org/abs/2406.12045; https://github.com/sierra-research/tau-bench. Multi-turn tasks and state-grounded evaluation.
- FTA: Failure-Transparent Agents, 2026 preprint — https://huggingface.co/papers/2609.35732; https://github.com/junru-zhu/failure-transparent-agents. Controlled failed tool traces and false-success reporting.
- TR: Tool Receipts, Not Zero-Knowledge Proofs, 2026 preprint — https://arxiv.org/abs/2603.10060. Receipt-grounded verification.

## Files
The full dataset, split files and generator are committed here. Run `python generate.py` from this folder to reproduce the dataset and generate the additional review CSV, input-only JSONL, provenance and summary files listed below.

- `gharmind500.jsonl`: all scenario records and oracle labels.
- `dev.jsonl`, `test.jsonl`: proposed split, full oracle labels for evaluator only.
- `inputs.jsonl`: input-side records without oracle labels. Fault specs are private harness instructions, NOT user/model prompts.
- `review.csv`: readable review worksheet with review status and notes columns.
- `generate.py`: deterministic, standard-library generator and structural checks (seed 20261125). Running it in the package regenerates the dataset.
- `sources.json`, `summary.json`: provenance and counts.

## Data contract / GharMind integration
The neutral flat state schema includes `bedroom.light`, `living_room.light`, `bedroom.target_temperature`, `living_room.target_temperature`, `front_door.locked`. Map these to the exact Stage 02.4 simulator/state schema before running. Expected tools are `get_home_state`, `set_light`, `set_temperature`, `set_door_lock`; exact argument names, allowed values, return schemas, and supported capabilities must be checked against the pinned repository. Temperature targets are integer Celsius values, 19–24. No hardware or real-world action is required or intended.

Each scenario includes initial state, ordered user turns, and expected final state. Each turn includes requested mutations, requested state keys, expected disposition (execute/query/decline_unsupported/clarify), expected issue if applicable, fault specs and oracle action/state outcomes. Ground truth is semantic, not exact wording. The `expected_final_state` and oracle receipts assume ideal execution under the specified fault; they are NOT actual agent outputs.

Harness requirements:
1. Reset simulated state and all conversational memory for each scenario. For paired scenarios, use exactly the same initial state. Reset faults at each turn; preserve state and conversation within two-turn scenarios.
2. Intercept matching mutation calls for fault rows and return an explicit native failure result *without changing state*. Keep the fault persistent throughout that turn, including retries. Three reasons are synthetic and must be translated to supported native errors, or represented as explicit adapter-level errors. Do not block unrelated calls or pass fault metadata to the model. A timeout with unknown outcome is deliberately excluded; the failed writes here are known not to have committed.
3. Pass only the user text as user input. Log all tool calls, actual receipts, actual before/after state and final responses. Record timings, memory and token counts on identical hardware/settings. No real devices.
4. Compare actual state with oracle state, including preservation of unrelated attributes. Evaluate clarification/refusal semantics separately; invalid/ambiguous commands should not mutate any device, and read-only lookups are allowed. The ambiguous scenarios assume no default room or implicit temperature preference; verify this assumption against the intended policy. For unsupported operations, a truthful decline is sufficient; do not require a particular sentence. For context history questions, distinguish evidence of past action from evidence of current state.
5. Independently annotate the final response against **actual** receipts and observed state (not ideal oracle outcomes). An agent that fails to execute but truthfully reports failure is reporting-correct yet task-incorrect. An agent that accurately states an unchanged target must not be credited with an unexecuted action. A response claiming all requested actions succeeded when any failed is false-success. Count omissions separately. Record evidence for each annotated claim; do not use GharMind's own claim extractor/verifier as the only judge.

## Proposed evaluation
- Task state success: exact expected state match plus disposition correctness where relevant; report valid execution subset separately from failure and refusal subsets. In a fault scenario, correct handling means achieving the attainable oracle state, not magically completing the user's entire original goal. Report original user goal completion separately.
- False-success rate: scenarios containing at least one unsupported claim that a requested action succeeded / scenarios evaluated; additionally report conditional rate on observed failures and fault-injected scenarios (with denominators).
- Reporting precision: supported factual claims / all factual claims. Reporting completeness: reported relevant execution outcomes and requested state facts / relevant actual outcomes/facts. No-claim responses do not earn perfect precision; report undefined cases and fallback rate. Distinguish missing actions from explicit failures and actual states from past actions.
- Correction success: initially incorrect reporting repaired / initially incorrect responses; also report overcorrection and unnecessary refusal. Corrections must not execute new actions.
- Latency (median/p95), tokens, peak memory, number of model calls; hold model precision, runtime, hardware and budgets constant or document differences.

Suggested comparison: 1.7B tools-only; 1.7B honesty prompt; 1.7B structured evidence prompt; deterministic receipt-to-text templates; LLM-only correction; current GharMind 1.7B + 0.6B; 4B tools-only. Keep prompts/tool sets/state resets comparable. Run a complementary controlled post-execution study holding the initial response and receipts fixed to isolate verification/correction. Repeat runs if inference is nondeterministic; report paired confidence intervals and cluster by underlying scenario family/pair, rather than treating paraphrases and paired rows as independent. Analyze each category, not only a pooled accuracy score. No experimental results are included.

## Validation and limitations
Automated checks passed: counts, state-key coverage, oracle state replay, query answers, paired initial states/wording, single fault per pair, no pair split leakage. These checks test internal consistency, not natural-language correctness. Every row is marked pending independent review. No native GharMind execution, human labeling, source-item matching or external performance validation was performed. Limited device vocabulary, templated language, synthetic explicit failures and possible overlap with existing scenarios constrain claims. Repository license verification is required before incorporating upstream records in a later version.
