---
name: rag-evaluation
description: Design, execute, or audit evaluations of retrieval-augmented generation systems, covering evidence sufficiency, citation grounding, controlled comparisons, and operating cost. Use when designing, running, or reviewing RAG evaluations; not for implementing retrieval or parser fixes under an existing test contract.
---

# RAG evaluation

Establish the decision the evaluation supports (stage diagnosis, component attribution, system comparison, or release gating) and what is available: runnable code, corpus snapshot, query set, reviewed labels, frozen outputs, and compute budget.

## Select the deliverable

| Mode | When to use | Completion |
| --- | --- | --- |
| Design | No runner, corpus, or labels exist yet, or a protocol was requested. | Implementable protocol (splits, multi-set labels, controls, metrics, decision rule) plus missing prerequisites. |
| Run | A run, comparison, or scoring was requested, and either frozen outputs with labels or runnable system code, corpus, and queries are supplied. | Per-query outcomes and failure counts, numerators and denominators, and scope limits, from runs executed for this request or from the supplied outputs. |
| Assess | An existing benchmark, experiment, or report is under review. | Critique separating what the setup proves from confounded or unsupported claims, plus isolating controls. |

The requested deliverable decides the mode: a supplied runner does not turn a design or assessment request into a run. For a requested run, execute the available implementation instead of substituting a plan; when missing credentials, data, or packages block a step, name the gap and complete the rest. Never present fixture runs or unexecuted templates as production benchmarks.

## Labels, splits, and controls

- Cover version changes, conditional rules, permission boundaries, and unanswerable queries. Label the facts and conditions an answer requires, not one canonical chunk ID: accept any source set that establishes the answer, and define how newly surfaced valid passages are adjudicated.
- Match the split to the deployment claim. For unseen document or entity families, keep each family with its near-duplicates and revision chain in one split. For future revisions of known documents, split at a chronological cutoff and evaluate each query against the corpus version available at its effective date. A split of unseen queries over known documents supports no claim about unseen documents.
- To attribute an effect to one component, vary only that component, hold every other input and setting fixed, and let its outputs propagate downstream. When several components or budgets change together, report an end-to-end system comparison under explicit cost and latency bounds and credit no single stage.

Consult [metrics and reporting](references/metrics-and-reporting.md) for metric definitions and denominator rules, and [comparison protocols](references/comparison-protocols.md) for per-stage controls, uncertainty and judge calibration, including preference audits.

## Execute and score

1. Record the configuration: corpus snapshot, parser/chunker, index settings, model and prompt versions, cache state, and concurrency.
2. Run baseline and candidate on the identical query list; for supplied frozen runs, align each to the requested query IDs under the paired-comparison rule and go to step 3. Pass the system only the fields it would have at inference time, and join expected answers, answerability, and evidence labels by query ID afterwards. Retain raw outputs, retrieved lists, delivered passages, citations, errors, timeouts, and call/token counts.
3. Score the retrieved list and the delivered context separately. Use the delivered context for any claim about what the reader could support (retrieving a summary chunk does not mean leaf documents were read), and compare the two per query to place a loss between retrieval and delivery; they do not say whether reranking or packing dropped the evidence. Keep retrieval sufficiency, answer correctness, citation support, and unanswerable abstention separate.
4. Use deterministic assertions where properties are decidable, and calibrate LLM or semantic judges against human-scored examples, checking position bias and run-to-run variance.

## Mistakes that invalidate RAG evaluations

- Dropping timed-out, crashed, or refused queries from accuracy denominators inflates quality, and scoring an empty refusal as `100%` supported claims hides it; mark `0 / 0` claim denominators `not applicable` and report answered rate beside accuracy.
- Counting `[doc_1]` as grounded because `doc_1` appears in the prompt misses citations whose text applies to a different entity, revision, or condition.

## Report

State the delivered mode, report per-query outcomes and workload slices alongside `numerator / denominator` aggregates, include ingestion or refresh cost when comparing architectures, and state whether the evidence supports component attribution, system comparison, or neither.

For package provenance only, see [sources](references/sources.md).
