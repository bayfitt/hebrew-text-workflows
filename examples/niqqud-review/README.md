# Sefaria niqqud review loop
This experiment separates pointing (Luna), source-bound error adjudication (Sol), deterministic scoring, and acceptance. An optional one-instruction prompt challenger must improve a separate tuning batch without making any genre worse. Adoption restarts the current prompt's holdout counts. The evaluator never supplies held-out gold or held-out errors to either tuning stage. A score counts full word-mark agreement with the named witness; alternative legitimate readings are not necessarily errors. Refused/held rows count as misses.

Qualification requires at least 500 held-out words per genre and a 95% Wilson lower bound at or above 99% exact word agreement in each genre. It is a benchmark on the included named witnesses, not a guarantee for a whole library. Copyrighted, unresolved or privately edited data isn't part of the public sample.

One resumable signed-in Codex round:
```sh
python3 scripts/niqqud_review_loop.py \
  --input examples/niqqud-review/public-domain-sample.jsonl \
  --state ./local-review-state --reviewer gpt-6-luna --judge gpt-6.1-sol \
  --once --allow-review
```
Omit `--once` to continue bounded rounds until qualification or sample exhaustion. Choose model IDs available to your Codex account. Do not commit local review state, judgment outputs or nonpublic inputs. This tool doesn't call a library API or save into Sefaria. It does use signed-in model allowance; no separately supplied API key is used.

The JSONL format requires `source` (unpointed), `gold` (named pointed witness), `genre` and `license`. Each included row also credits the work, edition, exact native address, source URL and hashes. The 192 excerpts are from the named Torat Emet Mishnah and Mishneh Torah editions marked Public Domain in the Sefaria export; code licensing does not relicense the texts. Supply authorized exact witnesses for additional genres. An optional `evidence` list may provide contextual `translation` or `commentary` entries with `ref`, `text`, `source_url` and `license`; Sol receives those only for a difficult tuning case. It does not treat them as pointed witnesses or send them to Luna's holdout test.
