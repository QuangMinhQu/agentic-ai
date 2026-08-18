# Prior art for the three residual defects

Scope: the three limits recorded under *"Three honest limits that genericity of form does not
buy"* in `SKILLS_V2_ARCHITECTURE.md`. Question asked: **does industry already have a method
for these, or are we inventing?** Answer: all three are named, mature problems with adopted
solutions in adjacent fields, and two of the solutions are close enough to copy almost
directly.

Sources are industry documentation, vendor reports and GitHub issue threads — no papers, per
the project's research strategy. The ARIS literature skills (`exa-search`, `gemini-search`)
have no MCP backend installed on this machine; built-in web search was used instead.

---

## Defect 1 — the 0/0 quadrant

**Ours:** a selector that matches nothing in the template and nothing in the content is
either dead or a legitimate shape the corpus happens not to carry. At analysis time the two
are provably indistinguishable, so the map ships a `WARN` and hopes.

### This is the SIEM industry's most-studied failure

A Sigma detection rule with a typo in a field name (`TargetImge` for `TargetImage`) is valid
YAML, converts cleanly to every backend, passes every static check, and **never fires** —
"silent by construction". CardinalOps' 2025 *State of SIEM* report, across hundreds of
production environments and 13,000+ unique rules, measures **13% of deployed rules broken**
this way, typically through missing fields and misconfigured sources. It is exactly our
defect: an artifact that is internally consistent and semantically inert.

**The adopted answer is fixtures, and the exit code is the gate.** Detection-as-code
pipelines require every rule to ship with two synthetic events:

* a **true-positive fixture** the rule must match,
* a **benign fixture**, close to the attack, it must not match.

CI runs the compiled rule against both and rejects the merge if either assertion fails; the
naming convention is a paired `t1059_001_positive.json` / `t1059_001_negative.json`.

**The one non-obvious rule, and it transfers directly:** *the fixture must be built
independently of the rule, from what the telemetry actually looks like — never derived from
the rule itself, because a fixture built from the rule replicates the rule's typo and gives
false confidence.* Our equivalent: an example written by reading the **template's cluster
text** is not independent; it must be written as *what a future document will contain*.

### The escape hatch already has a name too

PurgeCSS/Tailwind hit the identical wall from the other side: static analysis cannot see
class names assembled at runtime, so purging removes styles that are genuinely used. The
adopted solution is an explicit **safelist** — literal strings or regexes the tool must keep
even though nothing references them. That is precisely what our `skipped` reasons and
`"required": false` are, and it confirms the shape: an unfalsifiable case gets an explicit,
reviewable declaration rather than a silent pass.

### And the enforcement shape is ESLint's

ESLint's `RuleTester` is moving toward failing a rule that *declares* a capability nothing
exercises — "if the rule is marked as `fixable` and no tests produced a fixer, error". A
declared-but-unexercised capability is treated as a defect, not as an unknown. That is the
exact enforcement level our WARN is missing.

### How it lands here

Add one optional field per role in `pick.json`:

```json
{ "id": "reference", "style": "Tpl Ref Entry",
  "match": { "block": "Para", "section": "^(References|Tài liệu tham khảo)" },
  "example": "[1] Kidney Disease: Improving Global Outcomes, 2024.",
  "counter_example": "The reference implementation is described in Section 3." }
```

Step 6 already runs the build's own matcher; it runs it once more over a synthetic
one-block document per role. `example` must match, `counter_example` must not. A role that
scores 0/0 against both corpora **and** has no example becomes a `MAP REJECT` instead of a
`WARN` — the 0/0 quadrant stops being unfalsifiable, because the author is now required to
state what would falsify it.

Cost: one line per role, inside the block that already exists. Honest limit, and Sigma has
the same one: a self-authored example proves the selector is not dead, never that it selects
the right thing. That is what the negative fixture is for, and it is still not proof.

---

## Defect 2 — closed-world only protects the dimension you closed over

**Ours:** every check validates `styles[]`, `roles[].match` and coverage, because that is
what two runs on one template produced. Nothing validates `roles[].as`, list/numbering
behaviour, or anything on the build side.

### The discipline is mutation testing, and we have been doing it by hand

Our fault-injection matrix — inject an instance never observed, watch the check fire — is
hand-rolled **mutation testing**. The mature version generates the mutants mechanically
(operators that flip a comparison, drop a token, change a constant), runs the checks against
each, and reports a **mutation score** = killed / total non-equivalent mutants. Stryker (JS)
and PIT (Java) do this automatically; a surviving mutant is a hole in the check set, stated
as a number rather than as a feeling. Industry rule of thumb: above ~80% is a strong suite.

The relevant property for us is not the tooling — neither Stryker nor PIT eats a `map.json`
— but the **generator**: mutants are produced from the artifact's own grammar, so they cover
dimensions nobody thought to look at. That is the exact gap this defect names.

### The cheap half: close every dimension at once

JSON Schema's `additionalProperties: false` and Rust serde's `#[serde(deny_unknown_fields)]`
exist for one reason: an unknown key is a typo or a stale field, and silently ignoring it is
how config bugs survive. Schemars maps one to the other precisely because the pairing is
standard practice.

We apply this to `styles[]` only. `roles[]` and `match{}` accept any key silently — so a
role carrying `"pattern_"`, `"selection"`, or a misspelled `"requred": false` is accepted
today, and `required` silently defaults to true. That is a dimension we closed over nowhere.

### How it lands here

1. **Extend the whitelist to every object in the map**, not just `styles[]`:
   `roles[]` ⊆ {id, style, match, as, required, why, example, counter_example} and
   `match{}` ⊆ {block, level, index, pattern, section, after} — the second set is already
   documented in `apply_roles.lua`'s header, so it is measured, not chosen. ~6 lines in the
   existing validator, and it closes an entire dimension rather than an instance.
2. **A mutant generator as a test asset** (not a skill file): walk a known-good `map.json`,
   emit one mutant per (field × operator) — drop a required key, add a foreign key at each
   level, flip a boolean, rename a style so a reference dangles, break a `basedOn` chain,
   swap `%d` for `\d` — and assert every mutant is rejected. The output is a mutation score
   for the check set. Runs offline, no model, ~40 lines, and it answers *"are we still
   patching?"* with a number.

---

## Defect 3 — tier 1 moves failure modes rather than deleting them

**Ours:** a generated contract cannot hold a fabricated number, but it can silently omit a
row and still read as authoritative; and a generated map can be hand-edited afterwards.

### (a) Completeness is a reconciliation test, and it has standard implementations

Data engineering solved "did the generated output lose rows" long ago: **row-count
reconciliation** between source and target. `dbt_utils.equal_rowcount` asserts two models
contain exactly the same number of rows, and is used specifically to catch records
inadvertently dropped by a transformation; `dbt-expectations` and Great Expectations ship the
same assertion under `expect_table_row_count_to_equal_other_table`.

Our completeness assertion currently checks **existence** (does this ledger file exist). The
industry form is stronger and no more expensive: assert **equality of counts** between source
and rendered output — `used-styles.txt` lines == contract style rows, roles in map == role
rows == dry-run lines. Existence catches a step that never ran; count equality also catches a
generator that ran and dropped something.

### (b) "Was this generated file hand-edited?" is a solved CI pattern

The canonical answer is not a hash: it is **regenerate and diff**. Re-run the generator into
a clean tree and `git diff --exit-code`; a non-empty diff fails the build. `cruft diff
--exit-code` ships exactly this for template-generated projects. It is stronger than our
`body_sha` in one respect — it also catches drift in the *generator* — and weaker in another:
it needs the inputs and the generator to be present, which the build machine does not have,
since `pick.json` lives in the analysis ledger.

So keep both, at different stations: `body_sha` at gate 10, where the build sees only the map;
regenerate-and-diff in the repo, where the ledger is present.

### (c) Our stamp is an unsigned in-toto predicate

SLSA provenance is "a signed, machine-verifiable claim that a specific artifact was produced
from a specific source by a specific build process", carried as an in-toto attestation:
a **subject** (the artifact), a **predicate type**, and a predicate naming the **builder** and
the **resolved inputs** with their digests.

Our `compiled` object is the same structure, hand-rolled: subject = `map.json`, builder =
`map-compiler v2`, inputs = `pick.json` + `clusters.tsv`. Two things the vocabulary suggests
changing, both cheap:

* **Digest each input separately** instead of one combined `inputs_sha`. A mismatch then names
  *which* input changed — today it says only that something did.
* **Record the tool version alongside the name.** A map compiled by an older compiler is a
  different provenance claim, and gate 10 currently cannot tell.

Signing is out of scope: no key infrastructure, one machine, and the threat model is a model
improvising, not an adversary.

---

## Summary

| Defect | Named as | Mature source | Lands here as | Cost |
|---|---|---|---|---|
| 0/0 quadrant | silent/broken rule; unfalsifiable selector | Detection-as-code fixtures (Sigma); PurgeCSS safelist; ESLint RuleTester | `example` / `counter_example` per role, matched through the existing filter; no example + 0/0 → REJECT | 1 line per role |
| unlooked-at dimensions | mutation testing; unknown-field rejection | Stryker / PIT mutation score; `additionalProperties:false`, serde `deny_unknown_fields` | whitelist every object in the map; a mutant generator as a test asset reporting a score | ~6 lines + ~40-line offline asset |
| generated artifact drift / silent omission | reconciliation; generated-code drift check; build provenance | `dbt_utils.equal_rowcount`; `regenerate && git diff --exit-code`, `cruft --exit-code`; SLSA / in-toto | count-equality assertions; regenerate-diff in repo + `body_sha` at gate 10; per-input digests in the stamp | small |

**What none of them solve.** Whether cluster #5 is a byline or a subtitle, and what to call
it. Sigma has the identical residue: a fixture proves a rule fires, never that it detects the
right thing. Every method above raises the floor for *dead, unknown, and tampered*; the
naming decision stays with the author and with the human checkpoint.

## Sources

- CardinalOps, *2025 State of SIEM Detection Risk* (5th annual) — https://cardinalops.com/wp-content/uploads/2025/06/25-CardinalOps-2025-State-of-SIEM-Report.pdf
- Ridgeline Cyber Defence, *Your Sigma Rule Converts Cleanly and Still Never Fires* — https://ridgelinecyber.com/blog/detection-passes-every-check-still-never-fires/
- Andrea Fortuna, *Building a CI/CD pipeline for Sigma rules* — https://andreafortuna.org/2026/06/22/sigma-cicd-pipeline/
- infosecB/detection-as-code — https://github.com/infosecB/detection-as-code
- PurgeCSS discussion #715, *Safelisting — Does It Work?* — https://github.com/FullHuman/purgecss/discussions/715
- eslint/eslint #18008, *Enforce that a rule marked fixable has a test case producing a fixer* — https://github.com/eslint/eslint/issues/18008
- eslint/eslint ca4d3b4, *stricter rule tester assertions* — https://github.com/eslint/eslint/commit/ca4d3b40085de47561f89656a2207d09946ed45e
- Stryker mutation score / mutation testing overview — https://qaskills.sh/blog/mutation-testing-stryker-guide
- json-schema.org, *object → additionalProperties* — https://json-schema.org/understanding-json-schema/reference/object
- Schemars, *Using Serde Attributes* (`deny_unknown_fields` → `additionalProperties: false`) — https://graham.cool/schemars/examples/2-serde_attrs/
- dbt-utils `equal_rowcount` — https://www.elementary-data.com/dbt-tests/equal-rowcount
- dbt-expectations `expect_table_row_count_to_equal_other_table` — https://www.elementary-data.com/dbt-tests/expect-table-row-count-to-equal-other-table
- cruft, `diff --exit-code` — https://cruft.github.io/cruft/
- SLSA, *Provenance* specification v1.0 — https://slsa.dev/spec/v1.0/provenance
- SLSA blog, *in-toto and SLSA* — https://slsa.dev/blog/2023/05/in-toto-and-slsa
