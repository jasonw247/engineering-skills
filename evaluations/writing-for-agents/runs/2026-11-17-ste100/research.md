# ASD-STE100 for agent writing: desk research

Reviewed 2026-11-17. Sources are design influences and prior evidence. They do not show that any rule set improves this skill. Pages that refused automated fetches are marked unverified, and no attempt was made to bypass them.

## The standard

- **Current issue:** Issue 9, dated 15 January 2025. Since Issue 6 (2013) it is free to obtain from ASD, but it is not openly licensed. The notice reads "a Copyright and a Trade Mark of ASD, Brussels, Belgium. All rights reserved" (European Community Trade Mark No. 017966390). Secondary sources say any reproduction needs written authority from ASD. The official FAQ, the downloads page, and the June 2026 STEMG white paper on AI all returned HTTP 403 to automated fetches, so the exact redistribution terms are **unverified**. ([Wikipedia](https://en.wikipedia.org/wiki/Simplified_Technical_English), revision 1385435053; [tcworld](https://www.tcworld.info/news/asd-ste100-issue-9-setting-a-standard-for-technical-documentation); [ASD news](https://asd-europe.org/news-media/news-events/news/simplified-technical-english-asd-ste100-issue-9))
- **Content:**
  - 53 writing rules in nine sections: words, noun clusters, verbs, sentences, procedures, descriptive writing, safety instructions, punctuation, and writing practices.
  - A dictionary of roughly 900 approved words, plus about 1,200 unapproved words with suggested alternatives. Each approved word has one meaning and one part of speech; for example, *test* is a noun only. Technical nouns and verbs outside the dictionary are allowed when they qualify under rules 1.5 and 1.12.
  - Limits: 20 words per procedural sentence and 25 per descriptive sentence; six sentences per paragraph; noun clusters of three words at most; one instruction per sentence; active voice, with passive allowed in descriptions only when the agent is unknown; no `-ing` forms outside technical nouns; no phrasal verbs.
- **Design intent:** aircraft maintenance documentation for readers whose first language is not English. The goals are comprehension, translation, and safety. The standard says it "is intended to be used with other applicable specifications" rather than alone.
- **Implication for this repo:** an MIT package can carry paraphrased rules but must not carry dictionary entries. A package without the dictionary cannot produce STE-compliant text, so it must not claim compliance. The trademark also argues against naming files or claims "ASD-STE100" beyond attribution.

## Fit against the current skill

| STE rule area | Current `writing-for-agents` | Assessment |
| --- | --- | --- |
| Approved vocabulary, one meaning per word | "Retain precise technical terms the audience needs" | **Conflicts.** Software meaning lives in terms like *idempotent* and *linearizable*. The technical-noun exemption depends on judgment the model applies inconsistently (see Ghinda below). |
| One term per concept | Not stated | **Adds.** Synonym drift is a real agent-instruction hazard. |
| Sentence limits of 20 and 25 words | "Neither brevity nor a lower jargon count alone establishes clarity" | **Partly conflicts.** Useful as a target for procedures; harmful when it cuts conditions from actions or splits causal chains. |
| One instruction per sentence; imperative, ordered steps; condition before action | Sufficiency checks; "use ordered steps when order matters" | **Adds detail** for procedures and runbooks. |
| Warning before the step, starting with a command or condition | "Keep qualifications that change a decision" | **Adds** placement guidance. Must not become boilerplate cautions. |
| Active voice; passive only for an unknown agent | Concrete subjects and verbs; technical-document-review keeps passive when the actor is irrelevant | **Mostly covered.** |
| No `-ing` forms, no phrasal verbs, no semicolons | None | **Poor fit** for software idiom (*roll back*, *log in*, *failing test*). Low value, and the rules are mechanical enough to lint. |
| Keep articles; no telegraphic style | None | **Adds.** Directly counters terse agent output that drops subjects. |
| One topic per paragraph; six sentences at most | "Develop each paragraph around one idea" | **Covered.** |
| Single register | "Match the requested voice" | **Conflicts** for PR text, explanations, and voice-specific drafts. |
| Agent-instruction design: triggers, sufficiency, completion evidence | Core of the skill | **Not addressed by STE.** Replacing the skill outright loses it. |

## Evidence: human readers

- Shubert, Spyridakis et al. (Boeing and University of Washington, 1995; summarized at CLAW 1996) gave 130 students procedures in Simplified English or not. Procedure A showed significantly better comprehension and location-finding; procedure B showed no significant effect. Non-native readers benefited most, but the subgroup was not tested statistically. In a translation study, Spanish improved, Chinese showed no difference, and Japanese had too few subjects. ([CLAW 1996](https://aclanthology.org/www.mt-archive.info/90/CLAW-1996-Holmback.pdf))
- Chervak and Drury (1996, HFES) found better comprehension with Simplified English aircraft workcards, mainly for difficult cards and non-native readers. A follow-up found fewer task errors. ([Buffalo](https://researchconnect.buffalo.edu/en/publications/simplified-english-for-aircraft-workcards/))
- Stewart (1998, UBC thesis) found no significant overall difference for non-native readers. ([UBC](https://open.library.ubc.ca/collections/831/items/1.0078187))
- Aikawa et al. (2007) found small gains in pre-neural machine translation from controlled-language input. Those rules were Microsoft's, not STE's. ([MT Summit](https://aclanthology.org/2007.mtsummit-papers.1))
- O'Brien (2003) compared eight controlled-English rule sets and found they share one rule. There is no agreed core rule set. ([EAMT](https://aclanthology.org/2003.eamt-1.12/))

These are 1990s studies of human-written STE for maintenance procedures, with small samples. None tests LLM-written STE, modern machine translation, or native-speaker engineers.

## Evidence: LLMs

- **No peer-reviewed study** tests STE in LLM prompts or STE written by LLMs. STEMG's June 2026 position (unverified, via secondary sources) endorses no AI tool and says plausible output "must not be confused with verified compliance."
- **Ghinda (14 Aug 2026), informal.** Claude and Codex each explained 4 code files, 2 sessions per condition, with 6 facts chosen per file, mostly before reading outputs. Facts lost relative to the no-style control:

  | Model | "Simple Technical English" | "ASD-STE100" |
  | --- | --- | --- |
  | Claude | 8.5% | 46.8% |
  | Codex | 43.3% | 40.0% |

  Under either instruction, Claude's sentences fell from about 18 words to 9 or 10. Losses were worst on the file dense with domain words. ([post](https://allaboutcoding.ghinda.com/explain-to-me-in-simple-technical-english/))
- **Wu (StashBase, 4 Oct 2026), informal.** In 2 runs per condition on low-terminology prose, all variants kept 8 of 8 facts and sentences got 35–40% shorter, but whole answers did not. The loose and strict wordings produced nearly identical output. ([post](https://stashbase.ai/blog/asd-ste100-claude/))
- **s-anand (1 Aug 2026), informal.** Adding "Answer in ASD-STE100" lowered judged quality and reduced the sources consulted. His advice is to reason first and simplify afterwards. ([post](https://www.s-anand.net/blog/simple-writing-hurts-thinking/))
- **Karpathy (2 Oct 2026).** He recommends asking an LLM to explain things in ASD-STE100, sometimes "80% of the way", because the standard is stringent. He presents this as a way to read model output, not a publishing standard. ([X post](https://x.com/karpathy/status/2105819303471976479), quoted via [Nardit](https://max.nardit.com/articles/karpathy-understanding-llm-outputs))
- **Controlled language for prompts:**
  - CNL-P did "(at least) no worse" than good plain prompts on 6 tasks. ([arXiv 2508.06942](https://arxiv.org/abs/2508.06942))
  - FASTRIC found the best level of formality depends on the model: one model fell from 0.90 to 0.39 at the most formal level. ([arXiv 2512.18940](https://arxiv.org/abs/2512.18940))
  - Prompt formatting alone can swing accuracy widely. ([Sclar et al., ICLR 2024](https://arxiv.org/abs/2310.11324))
  - Accuracy falls as the number of instructions grows. ([IFScale](https://arxiv.org/abs/2507.11538)) This matters for a skill that loads 53 rules.
- **Community skills:**
  - `danyuchn/asd-ste100-skill` leaves out the dictionary, offers strict and "STE-flavored" modes, and lints only structure. Its README says the linter "fixes the form of a text, not its substance."
  - `AminBlg/SimpleEnglish` defaults to a plain mode. Its 72.9–81% gains count its own linter's rule violations, judged by the same model family, not comprehension.
  - Practitioner consensus: use a loose version, keep identifiers, domain terms, and hedges, expect drift, and enforce with a linter (Vale) or hooks if compliance matters. ([HN thread](https://news.ycombinator.com/item?id=49114639); [Golubić](https://kgolubic.com/posts/asd-ste100-and-llms/); [Axiom Verity](https://axiom-verity.com/ste/guides/llm-prompt-for-simplified-technical-english))

## Alternatives

| Option | Scope | Availability | Machine-checkable | Fit |
| --- | --- | --- | --- | --- |
| Current skill (Google style guide, Humanizer, agentskills.io influences) | Prose and agent instructions | Local text, MIT | No | Baseline |
| ISO 24495-1:2023 plain language | Principles and a checklist; covers technical writing | Paywalled | No | Overlaps the current skill. Paywall blocks citing specifics. |
| US Federal Plain Language Guidelines | General plain language | Public domain (archived) | No | Overlaps the current skill |
| Google and Microsoft style guides | Developer documentation | Free online; Vale packages under MIT | Partly (Vale) | Already a source; Vale adds checks |
| Attempto Controlled English | Logic-mapped specifications | Parser on GitHub, no standard license | Yes (parser) | Too restrictive for prose |
| Caterpillar Technical English, IBM EasyEnglish | Industry controlled English | Proprietary | Proprietary tools only | Not adoptable |
| RFC 2119/8174 keywords | Requirement strength (MUST, SHOULD, MAY) | Free | Yes (regex) | Useful for agent instructions that need graded obligation |
| EARS templates | Requirement sentence patterns | Free | Pattern-checkable | Useful for specifications, not prose |
| DITA task topics | One command per step | OASIS open standard | Schema | Same procedure ideas STE contributes |
| Vale with STE-like rules | Sentence length, passive voice, word lists | Vale under MIT; STE packages partial or unclear license | Yes | Deterministic enforcement; matches `retro`'s preference for checks over prose rules |

Kuhn's (2014) classification places STE at P2E5N5S1: slightly more precise than full English but not machine-interpretable, and it keeps most of English's complexity. Plain language sits at P1E5N5S1. ([Kuhn](https://aclanthology.org/J14-1005.pdf)) For agents, STE's gain over plain-language guidance lies in its procedure and sentence rules, not in precise meaning.

## Hypotheses carried into trials

1. A loose STE subset helps procedures and agent instructions (step form, condition before action, warning placement) without losing facts.
2. A strict STE replacement loses facts and distorts technical terms and hedges, especially in text dense with domain terms.
3. A one-line "80% STE" rule shortens sentences without improving fact retention.
4. Clearer instructions do not raise a capable agent's downstream success when the facts are present. Rewrites can only lose there. The pilot supports this.
