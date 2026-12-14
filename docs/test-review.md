# MaskPipe test review and test design

A review of every existing test against Khorikov's four pillars (classical/Detroit school), plus a design for what is missing. It builds on [maskpipe-behavior-tests.md](maskpipe-behavior-tests.md). Numbers like **4.1** refer to rows in that file.

Method: I read every test and the code it covers, ran the suite, and broke production code **in memory** (a pytest plugin; `src/` untouched) to see which tests notice.

## Summary

| Suite | Tests | Keep | Rewrite | Delete | Verdict |
|---|---|---|---|---|---|
| `tests/behavior/` | 6 (32 rows) | 6 | 0 | 0 | Best part of the suite |
| `tests/presidio_codegen/test_presidio_parity.py` | 4 (15 rows) | 4 | 0 | 0 | Strong. One row has wrong data |
| `tests/maskpipe/test_doc_builder_adapters.py` | 6 | 6 | 0 | 0 | Fine. Rename only |
| `tests/maskpipe/test_anonymizer.py` | 11 | 5 | 5 | 1 | Mostly useful, some weak asserts |
| `tests/maskpipe/test_recognizer.py` | 7 | 4 | 1 | 2 | Mixed |
| `tests/maskpipe/test_doc_builder_adapters_integration.py` | 4 | 0 | 4 | 0 | Asserts almost nothing; 1 fails on env |
| `tests/presidio_codegen/test_presidio.py` | 10 | 1 | 6 | 3 | Tests structure and a test helper |
| `tests/maskpipe/test_context_enhancer.py` | 16 | 0 | 0 | **16** | **Cannot fail.** See below |
| **Total** | **64** | **26** | **16** | **22** | |

### Three findings that matter most

1. **`test_context_enhancer.py` protects nothing.** With `ContextEnhancer.__call__` replaced by `return doc`, all 16 tests still pass. The tests put spans in `doc.ents`, but the component reads `doc.spans["sc"]` by default (`style="span"`). So it sees no spans and returns straight away. The assertions then check counts that the test itself set up. Today the **only** tests that notice a broken context enhancer are two rows in `test_saving_pipelines.py`.
2. **The failing parity row has wrong test data, not a bug.** `987654321` is rejected by neither Presidio 2.2.366 nor the native entity: both reject `987654320`. The comment "Presidio rejects; added to native after audit" is not true in any commit. Fix the row to `987654320`. Presidio's own test suite confirms this: it expects 987-65-4321 to 4329 to be *detected* and rejects only the canonical sample 4320. The SSA reserves the whole range 987-65-4320 to 4329 for advertising, so rejecting it all would be a deliberate divergence from Presidio.
3. **~90 entities ship, and only 4 have tests.** Those are BSN, EMAIL and NUMBER through the behavior tests, and US_SSN through parity. 84 entities are generated from Presidio, and 89 have validators (checksums and similar). Those validators are the highest-value, lowest-cost code to test in the project. The custom-matcher path (`PHONE_NUMBER`, `CRYPTO`, two South African numbers) is not exercised by any test.

---

## Step 1: Classify the code

| Code | Quadrant | Test approach |
|---|---|---|
| Entity validators (elf-proef, Luhn, IBAN, SSN rules, the 84 generated ones) | **1. Domain / algorithm** | Exhaustive: valid values next to look-alikes. Test through a pipeline, because pattern and validator together are the unit of behavior (the pattern must also survive tokenization) |
| `span_filter.HierarchicalMergeFilter` | **1. Algorithm** | Through `DocBuilder` + pipeline (5.1–5.6) |
| `Recognizer.match` (outranking, score cap, custom matchers, validators) | **1. Algorithm** | Through a pipeline. Component-level is fine for the score rules |
| `ContextEnhancer` (window, dependency link, boost, floor, relabel) | **1. Algorithm** | Through a pipeline with `nl_core_news_sm` (needs lemmas and a parse) |
| `Anonymizer._make_masked_doc` (text reassembly, redactor kinds) | **1. Algorithm** | Component-level with `spacy.blank`, plus behavior rows |
| `StructuredAnalyzer` (sampling, coverage × score, ents-vs-spans) | **1. Algorithm**, with one volatile input (the model extractor) | Through `analyze*` with a **keyed stub extractor** (see N4) |
| `DocBuilder`, `EntityMapper`s | **2. Adapter** (simple, faces external output) | A few output-based tests with fake model output, plus **contract tests** against the real models (N5) |
| `PipelineBuilder`, `partition_entities` | **2. Controller** | Integration only: every behavior test already goes through it. Never test `partition_entities` directly |
| `Entity` dataclass, `constants`, `util` pickles, mapper constants, default configs, `labels` / `__len__` / `__contains__` | **3. Trivial** | **Don't test** |
| `tools/presidio_codegen` (generator) | **2.** (its *output* is quadrant 1) | Test what it generates (parity with Presidio), not the shape of its intermediate dicts |

Nothing is in quadrant 4. There are no real out-of-process dependencies apart from model downloads and the file system (a managed dependency; `tmp_path` is the right tool, as `test_saving_pipelines.py` already does). **No test in this project needs a mock.** The only legitimate doubles are stubs for *external model output* (plain dicts/objects shaped like GLiNER/HF/OpenMed results).

---

## Step 2: Per-test review

Severity order: resistance-to-refactoring and "cannot fail" problems first.

### `tests/maskpipe/test_context_enhancer.py`: delete all 16, replace

| Test | Problem | Regression it catches today |
|---|---|---|
| `test_skip_already_enhanced_spans`, `test_wrong_label_no_processing`, `test_token_pattern_with_lower_attribute`, `test_context_window_before_span`, `test_context_window_after_span`, `test_context_window_too_narrow`, `test_multiple_patterns_different_labels`, `test_multiple_entities_same_label`, `test_empty_document`, `test_document_with_no_entities`, `test_no_patterns_added` | Spans in `doc.ents`, component reads `doc.spans` → early return. Most assert `len(ents)` (unchanged input) | **None** (confirmed by mutation) |
| `test_default_score_capped_at_one` | Same, plus a conditional assert (`if len(...) > 0`) | None |
| `test_style_ent_vs_span` | Uses `style="ent"` but adds no patterns, so it returns early | None |
| `test_custom_spans_key` | Asserts the key the test itself put there (tautology) | None |
| `test_add_patterns_extends_list` | Asserts the private `_patterns` | None (implementation detail) |
| `test_default_initialization` | Pins config defaults | None. Breaks on any intended default change |

Replace with N1 below. Nothing is lost, because nothing was protected.

### `tests/maskpipe/test_anonymizer.py`

| Test | Verdict | Why / fix |
|---|---|---|
| `test_zero_arg_callable` | **Rewrite** | A generator that is called once and then cached still passes (confirmed by mutation): there is one span, and the assertion is "≠ original, length 8" on a random uuid. CONTEXT.md promises *one call per span*. Fix: a counter generator on two spans → `"Naam NAAM-1 en NAAM-2"` (2.2) |
| `test_empty_redactor` | **Rewrite** | The data misleads. The masked span is the literal `"[PIN]"`, and the PIN `1234` stays in the output. Use `"PIN 1234 ok"` with the span on `1234` → `"PIN ok"` |
| `test_overlapping_spans_only_longest_kept` | **Rewrite (name)** | Both spans are the same length, so the name is false. It checks "two detections of the same value are masked once". Rename to `the_same_value_detected_twice_is_masked_once` |
| `test_preserve_surrounding_spaces` | **Rewrite** | Keep the first assert. The second compares token whitespace of the original doc, which spaCy makes immutable, so it can't fail. Regression it catches: none |
| `test_clear_redactors` | **Rewrite** | Two acts in one test. Arrange `add_redactors` + `clear()`, act once → `"[LABEL]"`. Or delete: `clear` is mostly used internally by `from_bytes` |
| `test_bytes_roundtrip` | **Delete** | Duplicates `test_saving_pipelines.py[bytes]`. Its one unique part (a zero-arg generator survives serialisation) is registered but never exercised. **Before deleting**, add a generator-redactor row to `test_saving_pipelines.py` |
| `test_no_redactors_registered` | Keep, rename | `an_entity_without_a_redactor_is_masked_as_its_label_in_capitals` |
| `test_fixed_string_redactor` | Keep, rename | Overlaps 2.1 |
| `test_one_arg_callable` | Keep, rename | `a_transform_redactor_receives_the_original_value` |
| `test_operator_exception_bubbles` | Keep, rename | `a_failing_redactor_stops_processing_instead_of_leaking_the_value`. This is a privacy guarantee worth keeping |
| `test_whole_doc_replaced` | Keep, rename | Edge case: the span covers the whole text |

### `tests/maskpipe/test_recognizer.py`

| Test | Verdict | Why / fix |
|---|---|---|
| `test_limit_to_max_score` | **Rewrite** | The name promises a cap at 1.0, but it asserts only that one span exists, so removing the cap still passes. Assert `score == 1.0` |
| `test_add_pattern_without_label_raises_error`, `test_add_pattern_without_pattern_raises_error` | **Delete** | They pin an *accidental* `KeyError('label')` from dict indexing. Adding real validation with a clear `ValueError` (an improvement) would break them. A missing key in a config dict is a technical precondition with no domain meaning. If you want validation, design it and test the designed error |
| `test_pattern_without_score_gets_default_score` | Keep, rename | Scores are observable: they decide masking at the threshold |
| `test_add_pattern_with_id` | Keep | `span.id_` is public and used by `remove_by_id` |
| `test_annotate_ents` | Keep | A config option with visible output |
| `test_no_duplicate_spans` | Keep, rename | `the_more_confident_pattern_wins_on_the_same_text` |

### `tests/maskpipe/test_doc_builder_adapters.py`: keep all 6

These are output-based, use fake model output (the right kind of double), and assert span text, label and score with literal expected values. Only the names need fixing: they mirror method names (`test_with_transformers_creates_span`). For example, use `hugging_face_output_becomes_a_scored_span` and `gliner2_confidence_is_used_as_the_score`.

The fakes can only drift from reality if nothing checks them against the real models, which is the job of the integration file below.

### `tests/maskpipe/test_doc_builder_adapters_integration.py`: rewrite all 4

- **Weak assertions:** "at least one span, labels are strings, 0 ≤ score ≤ 1". A mapper reading the wrong score key (falling back to the default 0.5) still passes. So does one that silently drops half the entities through alignment.
- **What they should be:** *contract tests* that keep the unit-test fakes honest. Assert `len(spans) == len(entities_returned)`, and that each span's text equals the text the model reported.
- **Environment:** `test_with_gliner_integration` fails because gliner 0.2.30 can't load its DeBERTa tokenizer under transformers 5.22. Transformers falls back to reading `spm.model` as a tiktoken file. Installing `tiktoken` only moves the error. **Corrected:** the cause is a missing `protobuf`, which transformers needs to convert a SentencePiece tokenizer; without it, it falls back to tiktoken. Adding `protobuf` to the dev group fixes it on transformers 5.22.
- **Speed:** they download models. Put them behind a marker (`@pytest.mark.models`, deselected by default) so the default run stays fast.

### `tests/presidio_codegen/test_presidio.py`

These tests go through `_convert_recognizer` in `tests/presidio_codegen/presidio_helpers.py`. That is a test-only re-implementation, not the generator in `tools/presidio_codegen/codegen.py` that produces the shipped files. So they don't protect the generated entities.

| Test | Verdict | Why / fix |
|---|---|---|
| `test_convert_all_returns_list` | **Delete** | It tests a list comprehension over a test helper |
| `test_convert_au_abn_recognizer` | **Delete** | Structural (`is not None` ×3). Superseded by the parity row below |
| `test_translate_context_returns_none_when_empty` | **Delete** | `None` vs `()` makes no difference to detection. Implementation detail |
| `test_translate_pattern_wraps_regex` | **Rewrite** | Pins the exact dict shape. An equivalent translation (anchors, a different attribute) would break it. Assert that a pipeline with the translated pattern detects what the regex matches |
| `test_translate_context_uses_context_boost` | **Rewrite** | Keep the score assert. Replace the `LEMMA` shape check with "the converted context words boost a match" |
| `test_convert_pattern_recognizer_produces_entity` | **Rewrite** | Structural. Turn it into a detection assert |
| `test_convert_pattern_recognizer_with_validator` | **Rewrite** | Positive case only. Add a value the validator rejects |
| `test_au_abn_validator_rejects_invalid`, `test_convert_uk_nhs_recognizer` | **Rewrite** | Move into parity style: a valid and an invalid value, checked against both Presidio and the native entity |
| `test_custom_context_boost` | Keep | |

### `tests/presidio_codegen/test_presidio_parity.py`: keep, fix one row

These are the best-designed tests in the repo: **Presidio itself is the independent source of truth**, so no expected value is invented.
- Change `"987654321"` to `"987654320"` in `BOTH_REJECT`.
- Correct the comment.
- Then generalise the file (N2).

### `tests/behavior/`: keep all 6

They follow every rule: public API only, real pipeline, no mocks, literal expected values, sentence names, one act. Notes:

- **`test_a_column_is_classified_as_pii_only_if_its_values_would_be_masked`** computes `would_be_masked` with production code. Normally that's a red flag, but here the behavior *is* "analysis agrees with masking", and the first assertion still uses a hard-coded label. Keep it.
- **Context coverage:** only two rows in `test_saving_pipelines.py` would notice a broken context enhancer. N1 fixes that.
- **Build cost:** `build_pipeline` calls `spacy.load("nl_core_news_sm")` each time, and `test_redaction` and the threshold test build one per row. That's acceptable now. If the suite grows, load once and copy with `nlp.from_bytes`.

---

## Step 3: What to add

Most behaviors are already listed in `maskpipe-behavior-tests.md`. Below are the **gaps this review found**, in priority order. Every one is a behavior test through the public API with real collaborators, and none needs a mock.

### N1. Context actually changes the outcome (replaces `test_context_enhancer.py`)

The rows already designed (4.1–4.8) go through `nl_core_news_sm`. Also add these, since they are the enhancer's own rules:

| Behavior | Example |
|---|---|
| A boosted score never exceeds 1.0 | span 0.8 + keyword → score 1.0 |
| A boost lifts a weak match at least to the floor | span 0.01 + keyword → 0.4 (`min_enhanced_score`), when the boost alone would give 0.36 |
| A span is boosted once, however many keywords are near it | `"BSN burgerservicenummer 692.015.644"` → 0.4 + 0.35, not + 0.70 |
| Running the pipeline twice on a doc doesn't boost twice | already-enhanced spans are skipped |
| Context words passed in from outside count wherever they are | `with_context_words(["bsn"])` on `"692.015.644"` → masked (4.4) |

Assert on masked text where you can. Assert on `ent._.score` only for the rows where the score *is* the rule (cap and floor).

### N2. The entity catalogue: parity with Presidio for every generated entity

**Generate the test data from Presidio's own tests, not the test code.**

At the pinned tag (2.2.366), `presidio-analyzer/tests/` has a `test_<name>_recognizer.py` for nearly every recognizer you generate from (110 files). They share one parametrize shape, written by Presidio's maintainers:

```python
("078-05-1123", 1, ((0, 11),), ...),   # text, expected_len, expected_positions, score ranges
("987-65-4320", 0, (), ()),            # rejected
```

Those rows are an oracle independent of your generator, so they are exactly what parity needs. The plan:

1. **Extractor** (`tools/presidio_codegen/extract_samples.py`). It finds each generated entity's Presidio test module at the installed version and AST-parses its parametrize rows for the sample texts (never importing or running them). Then it runs the real Presidio recognizer on each text and writes `tests/presidio_codegen/presidio_samples.json` with `{text, expected: [[start, end, text, score], …]}` per entity.
   - *Changed while building it:* the rows come in about 30 shapes, not one (validator tests such as `("pesel, expected")`, multi-recognizer tables, and so on), so parsing each shape's expectations would be fragile. Presidio's answer on its own inputs at the pinned tag is what its passing test suite asserts, and it still never comes from the generator.
2. **Run it as part of `gen_entity.py --update-all` and commit the JSON** (`--presidio-tests DIR` reads a local checkout instead of downloading). On a Presidio upgrade, the diff then shows which expectations Presidio changed, next to the entity diff.
3. **One hand-written test** reads the JSON and asserts that the native entity finds exactly the expected matches:
   - Compare offsets and text, at any score.
   - Use recognizer output after conflict resolution with the threshold at 0, context enhancer off.
   - Scores are not compared yet: see the validator decision under Status.
4. **A `DIVERGENCES` map,** `{(entity, text): cause}`, marked `xfail(strict=True)`, in `presidio_divergences.py`. Some rows legitimately differ, because maskpipe matches tokens while Presidio matches regexes over raw characters. `strict` makes a fixed divergence show up instead of staying silently excused. Each cause was assigned on evidence: the sample passes once that cause is removed in memory (validators that keep undecided results, or the text tokenized so each expected match is one token).

**Why data and not generated test code:**
- A single generic test is easier to read and change than ~90 generated files.
- The expected values must not come from the generator itself. Otherwise a generator bug is mirrored into the expectations, and the test passes by construction.

**Side benefits:**
- The default test run no longer needs `presidio-analyzer` installed: the data is committed, and the runtime `_convert_recognizer` helper and most of `test_presidio.py` can go.
- It would have prevented the wrong parity row in finding 2. Presidio's own test expects `987-65-4321` to be **detected** and only `987-65-4320` rejected.

**Why this order:** it is the cheapest regression protection for ~85% of the shipped code. It also catches the failure the codegen makes likely: a regenerate that silently changes a validator.

### N3. Hand-written validators and the custom-matcher path

These have no Presidio oracle, so use published test values. Use one parametrized "valid is masked, look-alike is not" test per entity (3.x):

| Entity | Valid | Look-alike |
|---|---|---|
| `CREDIT_CARD` | `4111 1111 1111 1111` | `4111 1111 1111 1112` (Luhn) |
| `IBAN` | `NL91 ABNA 0417 1643 00` | one digit changed |
| `PHONE_NUMBER` *(custom matcher)* | `0612345678`, `+31 6 12345678` | `1234`, a date |
| `CRYPTO` *(custom matcher)* | a valid BTC address | the same with one character changed |
| `IPV4` / `MAC_ADDRESS` | `192.168.1.10` | `999.1.1.1` |

The phone and crypto rows are the first tests ever to exercise `Recognizer`'s custom-matcher branch, including "score ≤ 0 falls back to `default_score`" and "validators also apply to custom matches".

### N4. Column analysis through each model adapter, with a keyed stub

Row 7.14 needs a fake `batch_extractor`. Make it **keyed by the cell text** instead of returning a fixed list:

```python
OUTPUT = {"anna@example.com": [{"start": 0, "end": 16, "label": "email", "score": 0.9}], ...}

def extractor(texts):
    return [OUTPUT.get(t, []) for t in texts]
```

If sampling, ordering or text-to-output pairing breaks, the classification changes and the test fails on the outcome alone. That holds without asserting how the extractor was called. Add one row each for `analyze_gliner`, `analyze_transformers`, `analyze_gliner2` (outer list unwrapped) and `analyze_openmed` (`.to_dict()`, `None` tolerated).

### N5. Contract tests for real model output (rewrite of the integration file)

For each of GLiNER, HF, GLiNER2 and OpenMed, run the real model on a fixed sentence and assert that **every entity it returns becomes exactly one span with the same text**.
- Keep them behind a `models` marker.
- This is the one place where the fake dicts in `test_doc_builder_adapters.py` and N4 are checked against reality.
- It also surfaces 6.8, where `strict` alignment silently drops partial words.

### Don't add tests for

`partition_entities`, `Entity`'s fields, mapper constants, `Recognizer.labels` / `__len__` / `__contains__`, default config values, `util` pickles, or any `_private` method. Everything with behavior among them is reached through N1 to N5 and the behavior file.

---

## Suggested order

1. **Five-minute fixes:**
   - The parity row (`987654321` → `987654320`).
   - The GLiNER environment (`protobuf`; see above).
   - `test_limit_to_max_score` assert.
   - The `test_zero_arg_callable` rewrite.
2. **N1, then delete `test_context_enhancer.py`.** Today the context enhancer has almost no protection.
3. **N3 (phone and crypto first),** since the custom-matcher path has no tests.
4. **N2,** the catalogue-wide parity test.
5. **N4 and N5.**
6. **Cleanup:**
   - The remaining rewrites and deletes, and the renames.
   - Before each deletion, check that a surviving test fails when the behavior it guarded breaks.

---

## Status

**Done:**

| Item | Change | Verified by breaking the code in memory |
|---|---|---|
| Parity row | `987654321` → `987654320`, comment corrected | Parity suite green |
| `test_limit_to_max_score` | Renamed `test_a_pattern_score_above_one_is_capped_at_one`; asserts the score is 1.0 | Fails when the cap is removed (the old test passed) |
| `test_zero_arg_callable` | Renamed `test_a_generator_redactor_gives_each_value_its_own_replacement`; a counter generator on two values | Fails when the generator is called once and reused (the old test passed) |
| N1 | `tests/behavior/test_context.py`: 6 tests, 18 rows (weak BSN + keyword variants, date of birth, outside context words, boost once, boost bounds, lemmas untouched) | Context enhancer removed: 12 rows fail. Lemmas lowercased in place: 1 fails. Floor removed: exactly the floor row fails |
| `test_context_enhancer.py` | Deleted | Nothing protected, see above |
| Bug: a rule match overwrote an existing span's score | Fixed in `Recognizer` (see below) | No fix: 2 rows fail. Fix without keeping the higher score: 1 row fails |

| N3 | `tests/behavior/test_formats.py`: 1 test, 28 rows plus 4 known gaps, for phone, crypto, credit card, IBAN, IPv4/IPv6 and MAC. Valid values are published test values. Look-alikes carry a keyword, so the validator is what rejects them | Custom matchers off: all 7 phone and crypto rows fail (the first coverage of that path). Validators off: all 6 checksum look-alikes fail |
| Bug: IBAN detected nothing | The regex was written in verbose style, but spaCy compiles it without flags; it now starts with `(?x)`. The validator passed a `Span` to schwifty, which crashes once the regex matches; it now passes `span.text` | Rows fail without the fix |
| Bug: "Bel me op …" didn't confirm a phone number | The Dutch model leaves "Bel" as its own lemma; added `bel` to the phone keywords | Row fails without the fix |

| N2 | `tests/presidio_codegen/test_presidio_samples.py`: one test, one case per sample, 1224 samples for 83 of the 84 generated entities (Presidio has no test for `MedicalLicenseRecognizer`). `tools/presidio_codegen/extract_samples.py` takes the sample texts from Presidio's own recognizer tests at the installed version and records what the real Presidio recognizer returns for each in `presidio_samples.json`; `gen_entity.py --update-all` now refreshes it. Matches are compared by offsets and text, at any score. Known differences are strict xfails in `presidio_divergences.py`, each with its cause | Found the three generator bugs below; each made samples fail until it was fixed |
| Bug: 6 generated entities crashed any pipeline they were added to | Presidio compiles with the `regex` module; spaCy uses `re`. `IT_DRIVER_LICENSE` had `(?i)` in the middle of the pattern; the 5 US healthcare-admin entities had a variable-width look-behind. The converter now moves inline flags to the front and skips patterns `re` cannot compile, with a warning | All 83 entities now build |
| Bug: generated patterns were case-sensitive | Presidio matches case-insensitively by default (`global_regex_flags`); the converter ignored that. It now adds `(?i)` | 33 samples (`k1a 0a1`, `c01234565`, …) passed after regenerating |
| Bug: CA_SIN and PH_TIN validators were inverted | Presidio's `invalidate_result` returns True for an *invalid* value. When folded into a validator, the generator flipped only constant returns, so `return not _luhn_valid(…)` stayed as is: every real SIN and TIN was dropped and only fakes were kept. Computed returns are now negated too | All CA_SIN and PH_TIN checksum samples flipped |
| N4 | `tests/behavior/test_column_analysis.py::test_each_model_adapter_classifies_a_column_from_the_models_own_output`: one row per adapter (`analyze_gliner`, `_transformers`, `_gliner2`, `_openmed`), each with the model's native output shape. The stub's output is keyed by cell text, and one cell holds no PII, so the expected result (`PERSON`, 3 of 4 cells × 0.9 = 0.675) depends on every cell getting its own output | Outputs paired with the wrong cells: all 4 rows fail. GLiNER2 not unwrapped, OpenMed `to_dict()` not called, transformers given the GLiNER mapper: each fails exactly its own row |
| N5 | `tests/maskpipe/test_doc_builder_adapters_integration.py` rewritten as contract tests: for GLiNER, transformers, GLiNER2 and OpenMed, every entity the real model returns becomes exactly one span with the same text, label and score. Behind a `models` marker, excluded by default (`[tool.pytest.ini_options]`), run with `uv run pytest -m models` | A wrong score key in the GLiNER or GLiNER2 mapper fails that model's test; the old tests passed (they only checked the score lay in 0–1) |
| GLiNER environment | Added `protobuf` to the dev group (see finding above) | GLiNER contract test passes |
| Step 6: Presidio tests | Deleted `test_presidio.py`, `test_presidio_parity.py` and the test-only `_convert_recognizer` helper (`presidio_helpers.py`): they compared the generated US_SSN with a re-implementation of the converter, not with Presidio. Added `test_presidio_context.py`: converted context words raise a match by the generator's boost (the one converter behavior the sample test, run without context, doesn't reach). `conftest.py` puts `tools/presidio_codegen` on the path | Before deleting: a scratch copy of `src/` regenerated with the multi-token step of `translate_pattern` disabled fails 112 samples (13 of them US_SSN); the US_SSN validator removed fails all 10 reject samples, which include every `BOTH_REJECT` value. Context enhancer off: both boost rows fail |
| Step 6: `test_recognizer.py` | Deleted the two tests pinning an accidental `KeyError`; renamed the other four | The deleted tests guarded no behavior (implementation detail) |
| Step 6: `test_anonymizer.py` | Rewrote the empty redactor (masks the PIN itself: `"PIN 1234 ok"` → `"PIN ok"`), dropped the space assert that couldn't fail, made the clear test one act, renamed the rest. Deleted `test_bytes_roundtrip` after adding a generator-redactor row (credit card → `<kaart>`) to `test_saving_pipelines.py` | The generator redactor lost on reload fails the new row for disk and bytes |
| Step 6: `test_doc_builder_adapters.py` | Renamed all 6 to plain-language facts | — |
| Bug: values the tokenizer splits leaked | Added multi-token patterns, in the style of `date.py`. Credit card: 4-4-4-4 (Visa/Mastercard/Discover) and 4-6-5 (Amex). IBAN: country + check digits, 2–7 groups of four, optional short tail. MAC: a run of hex-and-colon pieces with no spaces between them, because spaCy splits `DE:AD:BE:EF:CA:FE` and `AA:BB:1C:…` irregularly. Partial matches are left to the validators | The 3 strict-xfail rows flipped to XPASS. Validators off: the partial and look-alike rows fail, including `BE68 … 7034 voor`, where "voor" would otherwise be swallowed |

Full suite: 1197 passed, 158 xfailed (156 Presidio divergences, compressed IPv6, 4.7 context boost), 4 deselected (the model contract tests; `uv run pytest -m models` runs them: 4 passed).

**Known gap (strict xfail in `test_formats.py`):** `2001:db8::1`. Compressed IPv6 isn't matched, because the regex needs all eight groups. 
**Known Presidio divergences (strict xfails in `presidio_divergences.py`):** 156 of 1224 samples.
- **Tokens (101):** the regex accepts the value, but spaCy's English tokens don't line up with it. Examples: `M1 1AA`, `130 692 544`, `960121-1234567`, UUIDs (`e29b-41d4` stays one token), and `050594U903M` (split as a number plus the unit `M`). Hand-written multi-token patterns fixed the same problem for credit cards, IBANs and MACs.
- **Undecided validator results (41):** Presidio keeps a match its validator can't decide (`None`) at the pattern score; a maskpipe validator can only keep or drop, so it drops it (`DE123456789`, KR RRN/FRN test numbers).
- **Joined values (7):** a multi-token pattern with an optional separator runs across neighbouring values (`S9108268C T7572225C` becomes one match; `APP-456CV and KJA-999PZ` even matches through "and" now that patterns ignore case).
- **Skipped look-behinds (7):** the healthcare-admin values after a keyword (`Claim number: 1234567890123`) need the keyword-anchored patterns `re` can't compile.

**Not compared yet, the largest masking gap:** Presidio's `validate_result` returning True raises a match to 1.0 — 312 of Presidio's 854 sample matches. A maskpipe validator only keeps or drops, so the match keeps its pattern score (often 0.01–0.4) and stays below the 0.5 threshold without context. A checksum-valid Aadhaar, TFN or German passport number in plain text is masked by Presidio and not by maskpipe.

**Bug found while writing N1, now fixed:**
- **Cause:** spaCy shares custom attributes (`_.score`, `_.context`) between spans with the same offsets and label. When the recognizer matched text the doc already held a span for, setting its score overwrote the existing span's score.
- **Effects, each now a test:**
  - **A model's detection was weakened by a rule** (the realistic case). A model finds `692.015.644` as BSN at 0.6, and the dotted-BSN rule (0.4) overwrote it, so the value stayed unmasked. Test: `test_detection.py::test_a_model_and_a_rule_finding_the_same_value_keep_the_higher_confidence`.
  - **Running the pipeline again on a doc un-masked context-confirmed values** (unusual in practice). The second pass reset the boosted 0.75 to 0.4, and the context step skipped the span because it still had context. Test: `test_masking.py::test_processing_a_document_again_masks_it_the_same_way`.
- **The fix:** `Recognizer.match` no longer annotates a span the doc already holds for the same text and label. It keeps the existing span and raises its score only when the rule is more confident and the value is valid. With `overwrite=True`, existing spans are replaced as before.

**Still open:**
- Validator results: whether a maskpipe validator may return "certain" (raise to 1.0) and "undecided" (keep at the pattern score) besides keep/drop, as Presidio's do. This is a change to `Entity.validator` and `Recognizer`; it would close the masking gap above and the 41 undecided divergences. **Deferred:** you're reviewing Presidio's certain/undecided semantics first.
- 4.7 (a context pattern's own `score` sets the boost) is not implemented. `ContextEnhancer` always adds `default_score`, so the generator's `--context-boost` has no effect at runtime either. Strict xfail in `test_presidio_context.py`.
- Phone numbers are masked only with phone context: the matcher scores 0.4, below the 0.5 threshold, as Presidio does. **Decided: intended for now.** `0612345678` on its own stays visible.
