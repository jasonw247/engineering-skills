# Source provenance

Written locally on 2026-10-12 and tightened on 2026-11-12. The separation of `Design`, `Run`, and `Assess` deliverables is a 2026-10-12 local refinement. The retrieval recall formula (relevant retrieved divided by relevant, at a cutoff) matches the `recall` measure description in NIST `trec_eval`, checked on 2026-12-06. Reporting queries with no judged-relevant item outside the aggregate is this package's convention, not a claim about how `trec_eval` aggregates.

On 2026-12-24 we adapted [100x guidance on blinding, reversed pairs and judge controls](https://github.com/DeadInternetStudios/100x-engineer-skill/blob/48e37690f28e5705def3f4b787430ba2af3c42c3/evals/PROTOCOL.md#L28-L48) in local wording (MIT).
