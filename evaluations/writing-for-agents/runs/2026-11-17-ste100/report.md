# ASD-STE100 for agent writing: comparison and recommendation

**Recommendation: do not adopt STE100, either as a layer or as a replacement.** Record it as a compared source and keep the current package. The runtime instructions (`SKILL.md` and its rules) are unchanged. The only package change is a new entry in `references/sources.md`.

The decision rule was declared in `expected.json` before any trial ran. The results give "cite only":

- The strict replacement was worse on readability, distortion, and one regression case.
- The conditional layer matched the current skill on facts but ranked lower for readability and cost more tokens.
- Neither STE variant improved downstream task success. The downstream stage could not have shown a gain, because even the unrevised notes passed every check.

Research and per-rule fit are in [research.md](research.md). The protocol and pilot are in [protocol.md](protocol.md). Predeclared facts and checks are in [expected.json](expected.json), and per-output rows are in [results.json](results.json).

## Arms

- `no-skill`: no package.
- `current`: `writing-for-agents` as on `main`.
- `ste-layer`: the current skill plus a conditional controlled-English reference that paraphrases the STE sentence, procedure, and warning rules without the dictionary.
- `ste-replace`: the whole skill replaced by a paraphrase of all nine STE rule sections.
- `ste80`: no package, plus a workspace `AGENTS.md` line asking for output "about 80% of the way to ASD-STE100". This is the form that circulated after Karpathy's October 2026 post.

## Results

9 held-out and regression cases × 5 arms × 3 repeats = 135 fresh Codex sessions (`gpt-6.1-sol`, high effort). Facts and readability were graded blind by a fresh Claude session (`claude-opus-5-5`, no tools). Readability was ranked twice with different shuffles: 54 rankings per arm, where 1 is best of 5.

| Arm | Outputs keeping every fact | Facts lost or distorted | Unsupported additions | Hedge changes | Mean readability rank | Ranked last | Words per sentence | Actor tokens (mean) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `no-skill` | 26/27 | 1 | 57 | 18 | 2.11 | 3/54 | 10.9 | 51.9k |
| `current` | 27/27 | 0 | 43 | 12 | 2.57 | 2/54 | 11.6 | 55.0k |
| `ste-layer` | 27/27 | 0 | 32 | 8 | 3.09 | 5/54 | 11.1 | 61.5k |
| `ste-replace` | 25/27 | 2 | 42 | 16 | 4.33 | 37/54 | 9.9 | 62.7k |
| `ste80` | 24/27 | 3 | 41 | 18 | 2.89 | 7/54 | 9.5 | 47.8k |

What happened per arm:

- **Strict STE makes text choppier without making it more accurate.** `ste-replace` ranked last in 37 of 54 rankings. The grader's reasons were about form: very short disconnected sentences, and rules split into many fragmented steps (one revision of the agent instructions had 15). Fact retention was close to perfect in every arm. This model did not reproduce Ghinda's informal 40–47% fact loss. Against `current`, mean sentence length fell 15–18% for `ste-replace` and `ste80`, and by up to a third on the code explanation.
- **STE verb rules weaken definite claims.** In the design note, the source says that without fencing, nodes "would accept its writes and the two leaders would diverge". `ste80` turned this into "could" in 3 of 3 repeats and `ste-replace` in 2 of 3. `current` and `ste-layer` kept it in 6 of 6. That is the only fact case where arms separated, and it is the text densest in domain terms. Strict STE allows only simple verb forms, which leaves no room for "would".
- **The replacement breaks a regression case.** On `effective-prose`, the replacement rewrote text that was already effective in 3 of 3 repeats ("ends the wait", "before you retry"). Every other arm left it unchanged in 3 of 3. The replacement also hardened an optional formatting suggestion into an order and widened the test requirement to every change. Both are obligation changes that matter in agent instructions.
- **The layer is not a gain.** `ste-layer` had the fewest unsupported additions and hedge changes. It ranked behind `current` for readability in both shuffles (3.09 against 2.57) and used about 12% more tokens. Under the predeclared rule, a small drop in additions at lower readability is not an improvement.
- **The one-line rule is cheap but distorts.** `ste80` used the fewest tokens and ranked near `current`. It was also the most frequent distorter: 3 of its 3 design-note outputs weakened the consequence.
- **No arm changed downstream success.** All 30 arm outputs and all 6 runs of the unrevised source notes passed every hidden check. The executor was `gpt-5.6-luna` at low effort, and it followed the rambling notes as reliably as any rewrite. On these tasks, how instructions are written does not change a capable agent's success once the facts are present. Rewrites can only lose there, and none of these did.

## Findings beyond STE

- **The current skill does not beat `no-skill` on readability.** `no-skill` had the best mean rank in both shuffles (2.11). The skill's measured advantages were fidelity: 27/27 outputs kept every fact against 26/27, unsupported additions fell from 57 to 43, and hedge changes fell from 18 to 12. This is the first matched baseline for the package. It supports the meaning-preservation rules, not a readability claim.
- **The description misses ordinary writing requests.** In metadata-only routing, all three skill descriptions (current, layer, replace) failed to select the skill for five rewriting or explanation requests: incident summary, runbook, design note, code explanation, and the ambiguous sentence. All three selected it for an explicit STE request and for the "remove LLM-isms" cases. A trigger-based skill does not govern agent output in general. A house style for all output belongs in always-loaded instructions (`AGENTS.md`, `CLAUDE.md`, or a host output style), and that is a separate decision from this package.

## Checks and grading reliability

- `summarize.py` reports no completeness problems. Every arm, case, and repeat has an execution record, output, fact grade, metrics row, and, where applicable, a downstream check. No read-only input or skill copy changed.
- Rerunning the readability ranking with a new shuffle kept the arm order: `no-skill` < `current` < `ste80` / `ste-layer` < `ste-replace`. Between the two passes, 18 of 27 first places and 20 of 27 last places matched.
- The author checked all 6 distortion calls against the output text and agreed with each. Unsupported additions include harmless elaborations, such as a definition of *linearizable* or a general stop-on-failure rule in release instructions. Treat that column as a rate of unrequested content, not a count of harms.
- The `bootstrap-repo` package tests pass (32/32) after the `sources.md` change.

## Limits

- One actor model, one executor, and one grader family. Three repeats per cell.
- The fixtures, arms, and facts were all written by the author.
- No human readers, and in particular no non-native readers. Non-native readers are STE's actual design target, and the only measured human benefit (1990s maintenance procedures) concerns them.
- The STE arms are paraphrases without the dictionary. A dictionary-backed checker could behave differently but cannot ship in this MIT package.
- The ASD license terms and the STEMG AI white paper could not be fetched (HTTP 403). Restrictions are taken from the published copyright notice.
- Grader cost was about $9 (reported by the CLI). Codex usage is recorded per session in `execution.json`.

## Not done

- No `SKILL.md`, description, or registry version change. The `sources.md` entry ships inside the package. Bump the patch version at merge if reference-only changes are versioned. The bump is left out here to avoid a conflict with the open `verification-harness-skill` branch, which also edits `registry.json`.
- The routing gap and the readability null result deserve their own change and evaluation.
