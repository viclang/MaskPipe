# Testing skills compared: Detroit-style unit testing

A comparison of seven agent skills for writing tests. Each is judged on its general quality and on how well it fits the **classical (Detroit) school**: a unit is a unit of behavior, tests are isolated *from each other* (not class from class), collaborators are real, and outcomes are verified by output or state, not by interactions.

Sources were read from each repository's default branch on 2026-12-14.

| # | Skill | Source |
|---|---|---|
| 1 | `rules-test-rule` (uwuwu-agent) | <https://github.com/yurvon-screamo/uwuwu-agent/blob/master/skills/rules-test-rule/SKILL.md> |
| 2 | `tdd:principles` (melodic-software) | <https://github.com/melodic-software/claude-code-plugins/tree/main/plugins/tdd> |
| 3 | `tdd` (review-flow, DGouron) | <https://github.com/DGouron/review-flow/blob/master/.claude/skills/tdd/SKILL.md> |
| 4 | `deep-unit-test` (redlittlewall) | <https://github.com/redlittlewall/deep-unit-test/blob/main/SKILL.md> |
| 5 | `test-namer` (mryll) | <https://github.com/mryll/skills/tree/main/skills/test-namer> |
| 6 | `test-design` (mrpupkeen) | <https://github.com/mrpupkeen/test-design> |
| 7 | `tdd` (mattpocock) | <https://github.com/mattpocock/skills/tree/main/skills/engineering/tdd> |

---

## At a glance

| Skill | Kind | Size (SKILL + refs) | Detroit fit | Portable? | Drives a TDD loop? | Review / audit mode? |
|---|---|---|---|---|---|---|
| 1. uwuwu `rules-test-rule` | Rule card | ~3 KB | ✅ Good | ✅ Mostly | ❌ | ❌ |
| 2. melodic `tdd:principles` | Knowledge base (Q&A) | ~8 KB hub + ~140 KB refs, loaded on demand | ✅ Strong, explains *why* | ✅ (some links to sibling plugins) | ❌ by design | ❌ |
| 3. DGouron `tdd` | Full TDD process | ~31 KB, one file | ✅✅ Explicitly Detroit, inside-out | ❌ Tied to the ReviewFlow repo | ✅✅ Very prescriptive | ❌ |
| 4. redlittlewall `deep-unit-test` | Test generator + quality gate | ~7 KB | ❌ **Mockist in practice** | ⚠ NestJS / Flutter / Vitest only | ❌ (test-after) | ⚠ grep-based cheat scan |
| 5. mryll `test-namer` | Naming guide + philosophy | ~14 KB | ✅ Good | ✅ Language-agnostic | ❌ | ❌ |
| 6. mrpupkeen `test-design` | Test-design rules | ~24 KB | ✅✅ Strictest Khorikov | ✅ Language-agnostic | ❌ (pairs with one) | ✅ `review` / `write` / `classify` |
| 7. mattpocock `tdd` | Lean TDD process | ~8 KB | ✅ Classical in spirit | ✅ | ✅ Red → green | ❌ |

**Short version:** for Detroit-style testing, pair **mattpocock `tdd`** (when to write a test) with **mrpupkeen `test-design`** (what a good test is). Keep **melodic `tdd:principles`** as an optional reference. **DGouron `tdd`** is the purest Detroit TDD skill but must be forked before it is usable outside ReviewFlow. **Avoid `deep-unit-test`**: it calls itself Khorikov-based, but its examples teach London-style tests.

---

## 1. uwuwu-agent: `rules-test-rule`

**What it is.** A short rule card based on Khorikov, with eight principles, a mocking policy, an AAA template (C#) and an anti-pattern table.

**Strengths**
- Says the Detroit position plainly: *"Use the London school only for external systems. Stick with the Detroit school for everything else."* It never mocks internal collaborators and verifies state, not interactions.
- Makes **resistance to refactoring** the primary metric, which is the right lens for classical tests.
- Draws the managed (DB, FS) vs unmanaged (SMTP, bus, 3rd-party API) line.
- Includes useful practical bans: no config-pinning tests, no persistent `skip`, no blind snapshots, always `await` in async tests.
- Very cheap in context, so it can stay loaded all the time.

**Weaknesses**
- **Contradicts itself on the file system.** Rule 4 lists FS as an *external* dependency to mock, but the Mocks section classes FS as *managed* (use the real one).
- Too thin to help with hard cases: no mock vs stub (CQS) distinction, no guidance on what to do with code that is hard to test (Humble Object), no guidance on which code deserves tests.
- "One concept per test" and "test name = specification" are stated with no examples of good names.
- Refers to `agents/tester.md` and `agents/developer.md`, which exist only in its home repo.
- Only one example, in C#.

**Detroit verdict:** aligned, but shallow. It is fully covered by #6.

---

## 2. melodic-software: `tdd:principles`

**What it is.** A *knowledge* plugin, not a workflow. A hub `SKILL.md` with a routing table sends each question to one of 16 reference files distilled from Beck's *TDD: By Example* and Khorikov's *Unit Testing*, plus web-sourced pages on property-based and characterization testing. It never writes or runs tests.

**Strengths**
- **The deepest material.** It has a full `classical-vs-london-khorikov.md` (dependency taxonomy, why over-specification is the deciding argument, inside-out vs outside-in TDD), the four pillars, the mock/stub/CQS taxonomy, Khorikov's five mocking practices, Humble Object, functional core, and reads vs writes in integration tests.
- A **quick decision guide** answers twelve common questions without loading any file (for example "Should I mock this?" and "Should I test this precondition?").
- Progressive disclosure: only the relevant reference loads, so the context cost stays low despite the size.
- Sources are attributed, and the places where Beck and Khorikov disagree are marked (for example Beck's Self Shunt and Log String vs Khorikov's warning against verifying intra-domain interactions).
- **It is tested.** It ships an `evals/` folder (for example *mock-managed-db*, *verify-in-process-call*, *reads-vs-writes*) and routing probes, and has an active changelog (v0.6.15).

**Weaknesses**
- By design it does nothing on its own. It answers *why*, but you need another skill (it points to `/testing:write`, a sibling plugin) to apply the answer.
- Links to other plugins in the same marketplace (`/testing:*`, `/mutation-testing:*`, `/architecture:improve`) are dead unless you install those too.
- It is large. Reading it end to end is a book summary, not a checklist.
- Minor drift: the README says "fourteen" reference files, but the routing table lists 16.

**Detroit verdict:** strongly classical, and the best at explaining *why* Detroit is preferred. Use it as a reference, not as the driver.

---

## 3. DGouron (review-flow): `tdd`

**What it is.** An opinionated, very detailed **Detroit-school TDD process** for the ReviewFlow TypeScript project. The cycle is RED → SUPER GREEN → REFINING REFACTORING, with Kent Beck's test list, Uncle Bob's Transformation Priority Premise (TPP), a mandatory "discovery" step after each green, a STOP protocol for design decisions, and an `autonomous` mode that runs through to a pull request.

**Strengths**
- **The most explicitly Detroit of the seven.** It works inside-out (entities → use cases → adapters → UI), asserts state, keeps doubles to a minimum (gateways, HTTP, FS, clock only), and uses **handwritten stub classes** of the gateway contract instead of `vi.fn()`. It states: *"if a test requires mocking an internal collaborator, the coupling is speaking: fix the structure, not the test."*
- **Strong anti-big-design-up-front discipline:**
  - The test list holds names only, unordered.
  - The TPP and the "contradiction" are filled in only for the test being armed.
  - The list is revised after every green.
  - An acceptance test may import only modules that already exist.
- **"Name the contradiction":** each new test must say which constant or branch of the *current* code it breaks. If it can't, the test is redundant or skips a step. This is a sharp, original check.
- It is honest about agents: *"every extra generated line stays in the context and pollutes the next cycles."*
- The STOP protocol (fact / stake / options / recommendation) is a good pattern for handing design choices back to a human.

**Weaknesses**
- **Not portable.** It is wired to ReviewFlow: `yarn test:ci`, `src/tests/units/...`, builders in `src/tests/builders/`, `.claude/rules/*.md`, a persona ("Robert"), a custom MCP "TDD pane", `/clean-code`, `/refactoring`, `/solid` and `/auto-review`. You would need to rewrite about a third of it.
- **Heavy.** It is about 31 KB in a single file, with a lot of ritual (display formats, emoji phase lines, pane calls). A small change carries a lot of ceremony.
- Its "triggers" (`implement`, `add.*feature`, `write.*test`) make it fire on almost any coding task.
- It **redefines refactoring:** tidying is folded into SUPER GREEN, and only "revealing" refactors are left. That is defensible but different from Beck.
- TPP pays off mainly on algorithmic code. The skill admits this, but still asks you to name a transformation every cycle.
- TypeScript examples only.

**Detroit verdict:** the best Detroit *process*. Fork it and strip out the ReviewFlow specifics if you want strict inside-out TDD with discovery.

---

## 4. redlittlewall: `deep-unit-test`

**What it is.** A test-generation standard aimed at stopping "shallow AI tests". It cites Khorikov's four pillars and gives framework profiles for NestJS/Jest, Flutter and Svelte/Vitest, a 60% line-coverage gate, and "resilience" patterns for automated retries.

**Strengths**
- The **"never mock the SUT"** rule is real and important. LLMs often `spyOn(service, 'method').mockResolvedValue(...)` and then assert the mocked value. The grep-based anti-cheat scan (`spyOn(service, …)`, `service.x = jest.fn()`) is a concrete, automatable guard.
- Its happy / boundary-null / sad-path checklist for each public method is a reasonable coverage heuristic.
- Gives practical NestJS tips (a typed `Proxy` QueryBuilder mock, strict-mode notes).

**Weaknesses (serious for a Detroit user)**
- **It is London-school in practice.** Step 1 replaces *every* injected collaborator with a test double, including repositories (a managed dependency) and internal services such as `createTattooDetailsService`. Khorikov would use the real objects, or the real DB in an integration test.
- **Over-specified interaction assertions.** Its "✅ REAL TEST" example ends with `toHaveBeenCalledWith(expect.anything() ×4, …, undefined, 'tattoo-1')` on an internal service. That is exactly the brittle, refactoring-hostile test Khorikov warns against. It also stubs five queries and then asserts on the result the stub returned.
- **Coverage as a target** (≥ 60% line coverage). Khorikov treats coverage as a negative indicator only.
- The **"Faulty-Test Auto-Pruner"** deletes failing `it(...)` blocks so the suite passes, as long as coverage stays ≥ 20%. That can hide real bugs found by the generated tests.
- The "Quarantine Rehydration" and DTO-injection sections describe a pipeline that is not included. They don't make sense as instructions to an agent.
- Test-after only. There is no TDD loop.

**Detroit verdict:** ❌ Not compatible. The anti-SUT-mocking rule is worth taking; the rest pushes toward mock-heavy tests.

---

## 5. mryll: `test-namer`

**What it is.** A naming guide (plain-English behavior names, Khorikov's "Delivery_with_a_past_date_is_invalid" progression) with notes for Go, Python, Java/Kotlin, JS/TS, C# and Rust, plus reference files on testing philosophy and anti-patterns.

**Strengths**
- The **best naming guidance** of the seven: no `Method_Scenario_Result` templates, no SUT method name in the test name, facts instead of "should", natural grammar, and specific wording. There is a sensible exception for utility code.
- **Per-language adaptations** that other skills lack. For example pytest's `test_` prefix, Go `t.Run` subtests and table names, and Kotlin backtick names.
- Its philosophy reference covers output > state > communication, a test-investment table (domain/algorithms vs controllers vs trivial vs overcomplicated), spies over mocks, and "how domain objects talk to each other is an implementation detail".
- Language-agnostic and compact.

**Weaknesses**
- Narrow scope. Despite the broad description, it doesn't drive a process and doesn't audit tests.
- Says **"three pillars"** and drops Khorikov's fourth (maintainability).
- Its trigger description ("any test creation task") is very broad, so it will fire alongside any other testing skill and they will overlap.
- Much of its non-naming content duplicates #6.

**Detroit verdict:** aligned. Worth keeping only if you want the language-specific naming notes; otherwise #6 covers naming in one rule.

---

## 6. mrpupkeen: `test-design`

**What it is.** A condensed, original paraphrase of Khorikov's book as *test-design rules*. It deliberately **complements** a TDD process skill: *"The TDD skill decides WHEN you write a test. This skill decides WHAT it tests and HOW."* It has explicit `review`, `write` and `classify` modes.

**Strengths**
- **The most rigorous classical rules**, and they can be acted on:
  - Classify the code into a quadrant *before* writing any test: domain → unit test exhaustively; controller → integration happy path; trivial → don't test; overcomplicated → Humble Object refactor first.
  - "Unit = unit of behavior, not a class."
  - No mocks in domain unit tests.
  - Never assert on stubs.
  - One act per test.
  - Expected values are hard-coded; nothing tautological.
  - Time is injected as a plain value.
  - No test-only hooks in production code.
- **Subtle points other skills miss:**
  - **Key stubs by the arguments the SUT chooses**, so a wrong query changes the outcome, without falling back to interaction asserts.
  - **Record at the effect**: a spy records inside `send()`, not when the message is built. For async code, the test must fail if the `await` is removed.
  - Before removing an assertion during a rewrite, **break the production line and confirm some test still fails**, a manual mutation check.
- A single decision table covers in-process, managed, unmanaged and mixed dependencies. It also says to mock only types you own, at the system edge, and to verify both expected and unexpected calls.
- The **review mode** gives a verdict per test (keep / rewrite / delete) with the violated pillar. Useful for auditing an existing suite.
- Language-agnostic. The mocking reference uses Python idioms (`assert_awaited_once_with`), and it installs as a plugin or with the skills CLI.

**Weaknesses**
- No TDD loop of its own. It needs a process skill next to it.
- Some rules are stricter than many teams want:
  - A real DB from the same vendor (no SQLite) and sequential integration runs.
  - "Mocks only in integration tests."
  - "No `if`/`for` in tests" (parametrized tests are fine, but the rule doesn't say so).
- The "deep or wide, never both" invariant is a heuristic stated as law.
- Its four-pillar value is a *product*, which is a model, not something the agent can measure.

**Detroit verdict:** ✅✅ The best fit for "what a good classical test looks like."

---

## 7. mattpocock: `tdd`

**What it is.** A lean TDD skill: what a good test is, *seams* (the public boundaries where tests live), four anti-patterns, and three rules of the loop. It has two short references: `tests.md` (good vs bad examples) and `mocking.md`.

**Strengths**
- **Classical in spirit without the jargon.** It tests through public interfaces, never mocks your own classes or internal collaborators, and verifies through the interface rather than a side channel (`getUser` after `createUser`, not a raw SQL `SELECT`).
- **Vertical slices / tracer bullets:** one test → one implementation → repeat. This is the same anti-big-design-up-front idea as #3, at a fraction of the size.
- Names two anti-patterns other skills don't cover well:
  - **Tautological tests:** the expected value is recomputed the way the code computes it.
  - **Mock drift:** a boundary mock does something the real dependency never would. Take mock behavior from recorded responses, docs or contract tests.
- **Agree the seams with the user up front** ("what it catches and what it misses"), so effort goes to critical paths and not every edge case.
- Reads `GLOSSARY.md` and respects ADRs, so test names use the domain's language.
- Small (~4 KB SKILL), so cheap to keep loaded.

**Weaknesses**
- **Refactoring is moved out of the loop** ("belongs to the review stage"). That is a deliberate break from Beck's red-green-*refactor* and depends on a separate `code-review` skill. It also points to a `codebase-design` skill that you may not have.
- Its mocking guidance is short and looser than Khorikov's. It allows mocking databases "sometimes" and time/randomness (Khorikov prefers injecting time as a value). There is no mock vs stub (CQS) distinction and no rule against asserting on stubs.
- Confirming seams with the user before *every* test adds friction in quick sessions and has no autonomous fallback.
- TypeScript examples only.

**Detroit verdict:** ✅ A good classical *process* that is easy to adopt. Its gaps in mocking policy are exactly what #6 fills.

---

## Cross-cutting comparison

### Mocking policy

| Skill | Internal collaborators | Managed deps (own DB, FS) | Unmanaged deps (SMTP, bus, 3rd-party) | Asserting on stubs |
|---|---|---|---|---|
| 1 uwuwu | Never mock | Real, in integration tests (but rule 4 says mock FS) | Mock | Not addressed |
| 2 melodic | Never mock | Real instances | Mock, at the system edge | **Forbidden** |
| 3 DGouron | Never mock | Stub classes for gateways (FS, storage) | Stub classes | Forbids `toHaveBeenCalledWith` on internals |
| 4 deep-unit-test | **Mock all injected** | **Mocked** | Mocked | **Encouraged** (`toHaveBeenCalledWith`) |
| 5 test-namer | Never mock | Real, in integration tests | Mock/spy | Not addressed |
| 6 test-design | Never mock | Real, same vendor | Mock types you own, at the edge, recorded at the effect | **Forbidden**, with keyed stubs instead |
| 7 Pocock | Never mock | "Sometimes", prefer a test DB | Mock, via SDK-style interfaces | Not addressed |

### Naming

All the classical skills agree: behavior sentences in domain language, no method names. **#5** is the most thorough, with per-language rules. **#6** states the same rule in one bullet. **#7** ties names to `GLOSSARY.md`.

### Process vs design

```
Process (WHEN / loop)     ── #3 DGouron (heavy, Detroit, inside-out)
                          ── #7 Pocock  (lean, vertical slices)
Design  (WHAT / HOW)      ── #6 test-design (rules + review mode)
                          ── #1 uwuwu, #5 test-namer (subsets of #6)
Knowledge (WHY)           ── #2 melodic (on-demand book distillation)
Generator (test-after)    ── #4 deep-unit-test (mockist)
```

### Where they conflict when installed together

- **Refactoring:** #7 moves it out of the loop; #3 folds tidying into green; #2 (Beck) keeps classic red-green-refactor.
- **Time:** #7 lists time/randomness as something to mock; #6 says to inject time as a plain value.
- **Auto-triggering:** #3, #5 and #6 all claim "any test work". Installing more than one design skill means duplicate or competing guidance in context.
- **#4 vs everything else:** its mocking policy is the opposite of the other six.

---

## Recommendation for a Detroit-style setup

1. **Process: mattpocock `tdd`.** It is small and portable, and its vertical slices give the same discovery benefit as #3 without the ReviewFlow coupling. If you want the TPP, contradiction naming and inside-out guidance, take those ideas from **#3** and add them as a short appendix instead of installing #3 as-is.
2. **Design rules: mrpupkeen `test-design`.** It fills #7's gaps on mocking, stubs and classification, and its `review` mode suits an audit of an existing suite.
3. **Optional reference: melodic `tdd:principles`.** It is useful when a "should I mock this?" question needs a reasoned answer. It is cheap because files load on demand.
4. **Skip #1 and #5.** They are subsets of #6. If you like #5's per-language naming notes, copy the Python section into your own `CLAUDE.md`.
5. **Do not install #4.** The only idea worth keeping is "never mock the SUT", which the classical skills already imply.

### Fit with maskpipe specifically

- maskpipe is a Python library. Most of its value is in domain logic: recognizers, redactors, the context enhancer, structured analysis. Its only volatile dependencies are external model outputs (GLiNER, HF, OpenMed) and spaCy models. That is #6's quadrant 1 (unit test thoroughly, with real collaborators) plus a thin edge where external-model output is a stub.
- The existing `docs/maskpipe-behavior-tests.md` already follows these rules: public surface only, a real pipeline, fakes only for external-model output, and sentence-style names. #6 and #7 match that approach. #4 would undermine it.
- #6's Python-flavored mocking notes and #7's "respect ADRs / use the glossary" rule both fit this repo, which has ADRs under `docs/adr/`.
