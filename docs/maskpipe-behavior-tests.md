# MaskPipe: proposed behavior tests

Each test below checks something a privacy officer, data engineer or product owner would recognise ("a valid BSN gets masked", "a column of e-mail addresses is classified as EMAIL"). None of them checks how a single class or private method works.

## Ground rules

- **Drive the public surface only.** Use `PipelineBuilder` + `nlp(text)`, `DocBuilder`, and `StructuredAnalyzer.analyze*`. Never call `_normalize_redactor`, `_in_context`, `partition_entities`, `HierarchicalMergeFilter` or the mappers directly.
- **Assert on outcomes the user sees:** `doc._.masked`, `doc.ents` labels and texts, and `ColumnAnalysis` fields. Assert on scores only where a score *is* the product (column analysis) or the threshold gate.
- **Use a real pipeline.** One session-scoped fixture: `nl_core_news_sm` with `ner` disabled, plus `PipelineBuilder`. The only fakes are external-model outputs, which are just dicts and lists shaped like GLiNER, HF, GLiNER2 or OpenMed output.
- **Use realistic, domain-valid data.** Valid and invalid BSNs (elf-proef), Luhn-valid and Luhn-invalid card numbers, Dutch and English sentences.
- Name tests as sentences, for example `test_invalid_bsn_is_left_untouched`.

Tests marked **⚠ likely red today** are ones where my reading of the code says the current behavior differs from what the ADRs, CONTEXT.md or a user would expect. Those are the most valuable ones to write first.

---

## 1. Masking free text (core promise)

| # | Behavior | Example | Protects |
|---|---|---|---|
| 1.1 | Sensitive values are replaced and everything else stays the same, character for character | `"Mijn BSN is 692015644, bel 0612345678"` → `"Mijn BSN is [BSN], bel [PHONE_NUMBER]"` | core |
| 1.2 | The original text and its detections stay available after masking | `doc.text` unchanged; `doc.ents` still holds the BSN span with its score | ADR-0003 |
| 1.3 | Text without sensitive data comes back unchanged | `"Het weer is mooi"` → identical | core |
| 1.4 | An entity with no redactor configured is masked as `[LABEL]` | EMAIL without a redactor → `[EMAIL]` | ADR-0002 |
| 1.5 | Punctuation and spacing around a masked value are kept | `"(692015644)."` → `"([BSN])."`; `"BSN:692015644"` keeps no-space | core |
| 1.6 | **⚠** Trailing whitespace/newlines are handled the same whether or not PII is present | `"Geen PII\n"` keeps `\n`, but `"BSN 692015644\n"` loses it (`.rstrip()` only on the PII path) | core |
| 1.7 | Several values of the same type in one sentence are each masked | two e-mail addresses → two `[EMAIL]` | core |

## 2. Redaction strategies (ADR-0002)

| # | Behavior | Example |
|---|---|---|
| 2.1 | A fixed-text redactor gives the same replacement for every occurrence | `"[REDACTED]"` |
| 2.2 | A fake-data generator gives each occurrence its own value | counter-based generator → `"NAAM-1"`, `"NAAM-2"` |
| 2.3 | A transform redactor receives the original value | `lambda s: s[-3:].rjust(len(s), "*")` → `"******644"` |
| 2.4 | A redactor set at runtime beats the entity's default | `BSN.replace(redactor="[BSN]")`, then `add_redactors({"BSN": "XXX"})` → `XXX` |
| 2.5 | Precedence is by order: whatever was set last wins | `add_redactors` then `add_entities([BSN])` → entity default; reverse order → override. **Decided: order-dependent.** Amend ADR-0002's "always wins" |
| 2.6 | A redactor with an unsupported shape is rejected when it is registered, not when text is processed | a 2-arg callable → `TypeError` from `add_redactors` |
| 2.7 | Removing a runtime redactor falls back to `[LABEL]` | `anonymizer.remove("BSN")` → `[BSN]` |

## 3. Detection quality: validators reject look-alikes

| # | Behavior | Example |
|---|---|---|
| 3.1 | A valid BSN is detected; a 9-digit number that fails the elf-proef is not | `692015644` masked, `123456789` untouched |
| 3.2 | BSN is detected in common notations | `692.015.644`, `692-015-644`, `692 015 644`, 8-digit with implied leading 0 |
| 3.3 | Repeated-digit numbers are never treated as a BSN | `111111110` |
| 3.4 | A Luhn-valid card number is masked; a Luhn-invalid one is not | `4111 1111 1111 1111` vs `4111 1111 1111 1112` |
| 3.5 | **⚠** A valid BSN is labelled `BSN`, not `NUMBER`, whatever order the entities are registered in | `add_entities([NUMBER, NL_BSN])` vs `[NL_BSN, NUMBER]`: both patterns score 0.5 on the same tokens and the first one stored wins |

Add one *representative* test per country module whose entity has a checksum validator (positive plus negative). Don't test every regex; the codegen source (Presidio) is the oracle for those.

## 4. Context changes the outcome (ADR-0006)

| # | Behavior | Example |
|---|---|---|
| 4.1 | A weak match is only masked when a confirming keyword is nearby | `"Nummer 692.015.644"` (0.4, under the 0.5 threshold) untouched; `"BSN 692.015.644"` masked |
| 4.2 | Keywords match regardless of case or inflection | `"Burgerservicenummer"`, `"BURGERSERVICENUMMER"`, `"burger-service-nummer"` |
| 4.3 | A keyword far away in an unrelated clause does not confirm | keyword 15 tokens away with no grammatical link → not boosted |
| 4.4 | Context words supplied from outside the text (column name, metadata) confirm a match | `DocBuilder(...).with_context_words(["bsn"])` on `"692.015.644"` → masked |
| 4.5 | A generic date becomes a date of birth when birth context is present | `"Geboortedatum: 12-03-1985"` → ent label `DATE_OF_BIRTH`, masked `[DATE_OF_BIRTH]`; `"Datum: 12-03-1985"` → `DATE` |
| 4.6 | A keyword for one entity type does not boost another type | `"BSN"` keyword next to a phone number does not change it |
| 4.7 | **⚠** A context pattern's own `score` sets the boost size | pattern `score: 0.1` → +0.1; no score → `default_score`. **Decided: yes.** Today the pattern score is ignored |
| 4.8 | Context processing does not change the original document | `doc.text` and token lemmas are identical before and after |

## 5. Overlapping detections (ADR-0004)

| # | Behavior | Example |
|---|---|---|
| 5.1 | When two types claim the same text, the more confident one wins | external spans `PHONE 0.9` and `NUMBER 0.5` on the same digits → `[PHONE]` |
| 5.2 | Within one family, the more specific label wins even with a lower score | `date 0.9` + `date_of_birth 0.6` overlapping → `DATE_OF_BIRTH`, covering both ranges |
| 5.3 | Two equally specific labels in a family: the higher score wins | `first_name 0.7` vs `last_name 0.8` overlapping → `last_name` |
| 5.4 | Overlapping same-family spans become one masked region, not two | `"date"` over tokens 2–4 and `"date_of_birth"` over 3–5 → a single replacement |
| 5.5 | **⚠** Two adjacent but separate values stay two masked values | `"12-03-2020 15-04-2021"` → `"[DATE] [DATE]"`. **Decided.** Today: one `[DATE]` |
| 5.6 | Low-confidence detections are dropped; a score exactly at the threshold is kept | spans at 0.49 / 0.50 with threshold 0.5 |

Drive these through `DocBuilder` (external spans) + the pipeline, not by calling the filter.

## 6. Bring your own NER model (DocBuilder / mappers)

| # | Behavior | Example |
|---|---|---|
| 6.1 | GLiNER output can be masked without any rules | `[{"start":..,"end":..,"label":"person","score":0.9}]` → `[PERSON]` |
| 6.2 | HF output works with both `entity_group` and `entity` keys | aggregated vs token-level output |
| 6.3 | GLiNER2 nested output (single and list values) is understood | `{"entities": {"email": [{...}, {...}]}}` |
| 6.4 | OpenMed results (`.to_dict()`) are understood; a missing result is tolerated | stub object with `to_dict()`, plus `None` |
| 6.5 | Model labels can be renamed to your own vocabulary | `label_mapping={"person": "NAAM"}` → `[NAAM]` |
| 6.6 | An entity without a score gets the configured default | no score → `default_score` |
| 6.7 | Scores above 1.0 from a model are capped | 1.7 → 1.0 |
| 6.8 | **Decide:** a name the model only partly detected is still fully masked | HF sub-word output covers `"Jans"` of `"Jansen"`. Default `strict` silently drops it, so the name leaks unmasked; `alignment_mode="expand"` masks `"Jansen"` |
| 6.9 | Model detections and rule detections combine in one run | GLiNER `PERSON` + built-in `BSN` in the same doc |
| 6.10 | A batch keeps the per-text pairing of texts and model outputs | 3 texts → 3 docs, each with its own spans; a length mismatch raises |

## 7. Classifying columns in structured data (ADR-0007 … 0011)

| # | Behavior | Example |
|---|---|---|
| 7.1 | A column of e-mail addresses is classified as EMAIL | `{"email": [...]}` → `label == "EMAIL"` |
| 7.2 | A column without PII is `NON_PII` with score 0 | city names |
| 7.3 | A column that is common *and* confident beats a rare but very confident one | 10/10 cells `A @0.6` vs 1/10 `B @1.0` → `A` (0.6 > 0.1) |
| 7.4 | A mixed cell counts toward every label it contains | 8 cells NAME only, 2 NAME+SSN → NAME coverage 1.0, SSN 0.2 |
| 7.5 | Missing and blank cells don't dilute coverage | 6 emails + 4 `None`/`" "`/`"\t"` → EMAIL coverage 1.0 |
| 7.6 | A column of only nulls/blanks is `NON_PII` | |
| 7.7 | Non-string cells are analysed as text | integer `692015644` → BSN |
| 7.8 | The same input gives the same result every run; `random_state=None` is allowed to vary | run twice with `n` < column size |
| 7.9 | The column name acts as context | 9-digit valid numbers in column `"bsn"` → BSN with a higher score than in column `"x"` |
| 7.10 | Raw detections are only returned on request | `"entities"` key absent by default, present with `include_entities=True` |
| 7.11 | **⚠** An empty first column doesn't hide the other columns | `{"a": [], "b": [emails]}` → today returns `{}` for everything |
| 7.12 | **⚠** A column's result doesn't depend on which other columns are analysed alongside it | analysing `b` alone vs `{a, b}` with `n` < len → one shared RNG means `b`'s sample changes (see Q4) |
| 7.13 | **⚠** Column analysis agrees with masking, using the pipeline's threshold | spans @0.4, threshold 0.5 → `NON_PII`; same data with the threshold lowered to 0.3 → BSN. **Decided.** Today the rejected spans are counted |
| 7.14 | Each model adapter (`analyze_gliner`, `_transformers`, `_gliner2`, `_openmed`) classifies a column from its native output | one test each with a fake extractor |

## 8. Pipeline configuration and lifecycle

| # | Behavior | Example |
|---|---|---|
| 8.1 | Customising a built-in entity doesn't affect anyone else using it | `BSN.replace(redactor="X")` leaves `nl.BSN.redactor` as it was; a second pipeline still uses the default |
| 8.2 | Entity definitions cannot be changed after creation | assigning `entity.label = ...` raises; a list passed as `patterns` cannot be mutated afterwards to change detection (ADR-0005) |
| 8.3 | Disabling the anonymizer gives detection only | `disable=["anonymizer"]` → ents present, `doc._.masked is None` |
| 8.4 | Disabling the context enhancer means weak matches stay unmasked | ties to 4.1 |
| 8.5 | Pipeline-wide `label_mapping` renames labels in both the detections and the masked text | `{"BSN": "NATIONAL_ID"}` → `[NATIONAL_ID]` |
| 8.6 | **⚠** A pipeline saved to disk and loaded again masks exactly the same | `nlp.to_disk` → `spacy.load` → same `doc._.masked` for valid **and invalid** BSNs. `Recognizer.from_disk` doesn't restore validators, so `123456789` would get masked after reload |
| 8.7 | Same round-trip through `to_bytes`/`from_bytes`, including custom redactors (generator and transform) | |
| 8.8 | Processing texts in a batch gives the same result as one at a time | two texts via `nlp.pipe` vs two separate `nlp(...)` calls |

---

## Not worth testing (unit-of-code tests)

- `luhn_checksum`, `is_verhoeff_number` or `_elf_proef` on their own: cover them through "valid ID masked / invalid ID not" (3.x).
- `_normalize_redactor` for each signature: covered by 2.1–2.3 and 2.6.
- `partition_entities` dict shapes, `Recognizer.labels`, `__len__`, `__contains__`, `remove_by_id` internals.
- `EntityMapper.map` output dicts: covered end to end by 6.x.
- `_in_context` window arithmetic: covered by 4.1 and 4.3 in words, not token indices.
- spaCy's own guarantees (immutability of `Doc.text`).

---

## Questions where the intended behavior isn't clear

:::question
Should a redactor set at runtime with add_redactors still win if entities are added to the pipeline afterwards?

ADR-0002 says the runtime override "always wins", but calling builder.add_entities again after it replaces the override with the entity's default. This decides whether test 2.5 is a bug report or a documented limitation.

- [ ] Always wins — fix the code
- [ ] Order-dependent — document it, test the current behavior

Recommended: Always wins — fix the code
:::

:::question
Should a ContextPattern's own score set the boost size?

CONTEXT.md says yes (with default_score as the fallback). The ContextEnhancer ignores it and always uses default_score. No built-in entity sets a score today.

- [ ] Yes — implement it as CONTEXT.md says
- [ ] No — fix CONTEXT.md

Recommended: Yes — implement it as CONTEXT.md says
:::

:::question
Should two separate but adjacent values of the same type merge into one masked region?

"12-03-2020 15-04-2021" is masked as a single [DATE] today, because adjacent same-family spans merge. With a fixed placeholder that's harmless. With fake-data or encryption redactors, two values become one.

- [ ] Only merge when they overlap
- [ ] Keep merging adjacent spans

Recommended: Only merge when they overlap
:::

:::question
Should a column's classification be independent of the other columns in the same analyze() call?

All columns share one random generator. Adding, removing or reordering a column changes which rows the later columns sample, so their label can flip. That undercuts the reproducibility goal in ADR-0009.

- [ ] Yes — seed each column separately (for example seed plus column name)
- [ ] No — reproducible for identical input is enough

Recommended: Yes — seed each column separately (for example seed plus column name)
:::

:::question
Should low-confidence detections that the pipeline would not mask still count toward a column's classification?

When the conflict resolver drops every span in a cell for being under the threshold, the analyzer falls back to the raw spans and counts them anyway. So a column can be labelled BSN even though none of its cells would be masked.

- [ ] No — column analysis should agree with masking
- [ ] Yes — column analysis should be more sensitive than masking

Recommended: No — column analysis should agree with masking
:::

## Suggested order

1. The ⚠ tests: 8.6, 7.11, 7.13, 3.5, 2.5, 1.6. They are cheap and each one either finds a bug or pins down a decision.
2. Core promise: section 1 and 3.1/3.4/4.1/4.5.
3. Column analysis, section 7. It's the most ADR-backed and the easiest to break silently.
4. Everything else.

---

## Status: first batch (in `tests/behavior/`, all passing)

Run with `uv run pytest tests/behavior`. Uses `nl_core_news_sm` (a dev dependency) with `ner` disabled, as in the README.

Style, adapted from Presidio's tests: one test per behavior, many parametrized rows (valid values next to look-alikes), pipelines built once per module, shared helpers in `helpers.py`. Unlike Presidio, the expected value is the masked text or the label, never character offsets or scores.

| Test | Bug found | Fix |
|---|---|---|
| 8.6 `test_saving_pipelines.py` | A saved pipeline couldn't be loaded (`context_window` saved as a list); the disk reload lost validators; context patterns were never saved | `context_window: Sequence[int]`; `Recognizer.from_disk` loads validators; `ContextEnhancer` got `to_/from_bytes` and `to_/from_disk` |
| 7.11 `test_column_analysis.py` | An empty first column returned `{}` for every column | `n=None` now means "every non-null value of each column" |
| 7.13 `test_column_analysis.py` | Detections rejected by the threshold still classified the column | If the pipeline's conflict resolver sets `doc.ents`, the analyzer uses exactly those, so it agrees with masking |
| 3.5 `test_detection.py` | A valid BSN became `NUMBER` when NUMBER was added first | At equal confidence on the same tokens, a validator-backed label wins |
| 2.5 `test_redaction.py` | none: behavior as decided | ADR-0002 now says "whichever was set last wins" |
| 1.6 `test_masking.py` | Trailing whitespace was stripped when something was masked | Removed the final `.rstrip()` in `Anonymizer` |

Every new test fails on the code before the fixes (checked by stashing the `src/` changes).

Already failing before this work (not fixed here): `test_with_gliner_integration` (missing `tiktoken`) and `test_presidio_parity.py::test_both_reject_invalid_ssn[987654321]`.

Side note: the README's quick start uses `nl.BSN`, but the module exports `NL_BSN`.
