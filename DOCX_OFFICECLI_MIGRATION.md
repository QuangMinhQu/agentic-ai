# DOCX pipeline: migration to an officecli writer

**Status: the migration is done and wired.** The engine is reachable, documented and gated;
what remains is listed in §4 and none of it blocks a build. This file is the working state.

Opened 2026-08-10. Supersedes the officecli-related parts of `RA_SOAT_NHAT_QUAN_DOCX.md` §7-8.

---

## 0. The decision this migration implements

The user chose, 2026-08-10, to make **officecli the writer** and accept the loss of
mathematical formulas, reversing `invariants.md` §6 ("pandoc writes the document").

Reason, measured: pandoc's docx writer **unconditionally collapses a multi-section template
to one section**. A two-section template comes back with one `sectPr`. No gate saw it because
every gate was written against the pandoc pipeline. officecli writing into a copy of the
template preserves `sectPr`, `numbering.xml` and the style tree canonically, because it never
re-serialises the package from an AST.

The price is display equations: officecli `add --type equation` produced literal LaTeX in
6 of 6 files and one silently empty equation. **There is no math support on the new path.**
That is a stated limitation, not a bug to route around.

---

## 1. Verified state, 2026-08-10

Every line below was produced by a command, not by reading.

### The engine exists and works

`.opencode/skills/building-docx-from-template/scripts/build_docx.py` — 756 lines.

```
pandoc -t json  →  math check  →  map stamp check  →  officecli merge (template as base)
                →  strip body (keep sectPr-carrying paragraphs)  →  create_role_styles
                →  plan  →  PREFLIGHT  →  officecli batch  →  byte-level sanitise
```

Measured, same content, same grader (`experiments/skill-eval/scripts/grade.py`, 16 build
assertions):

| Case | pandoc writer | officecli writer |
|---|:--:|:--:|
| `test_format_template.docx` (2 sections) | 13/16 | 13/16, **both sections survive** |
| `no_style_format_template.docx` (Springer, direct formatting) | 15/16 | 14/16 |
| synthetic `full.md` (lists / image / table / code) | — | builds clean, `validate` passes |

Only remaining failures on the new path are A8/A9 — math. Cost: **7.9 s** per build, versus
15-39 min and 175k-338k tokens for the agent-driven path.

### The engine is wired (it was not, when this file was opened)

```
$ grep -rn "build_docx" .opencode/ --include=*.md   →  9 references, in both SKILL.md files,
                                                       gates.md, map-compiler.md and the agent
```

When this file was opened the count was **zero**: `building/SKILL.md` still told the agent to
run `pandoc --reference-doc`, and every number above had come from invoking the script by
hand. That was the highest-priority item and it is closed — see §3, T1.

### Five bugs already found and fixed (do not reintroduce)

1. **`ET.tostring` corrupts namespaces** — rewrites OOXML prefixes to `ns0:`, breaking the
   package (officecli then reports 0 headings). All part edits are byte-level regex surgery.
   The expert skill hit the same wall; theirs is `serialize_preserving_namespaces`.
2. **`updateFields` appended at the end of `settings.xml`** is schema-invalid. CT_Settings has
   a strict child sequence — insert before the first known later sibling.
3. **Images silently dropped.** pandoc 3.x wraps images in a `Figure` block; with no branch
   for it the build emitted 0 media parts and printed nothing.
4. **Role styles were never created.** The planner assigned style names but nothing defined
   the styles (old PREP step 2 did that). On Springer this produced real flattening while
   271/271 operations reported success.
5. **`w:pStyle` written with the style NAME, not the styleId** (`"Tpl Title"` vs `TplTitle`).
   Every role paragraph became a dangling reference — flattening again. The old pandoc path
   was immune because pandoc resolves `w:name` → id itself.

Plus one bug in the *measurement*: assertion A14 read a run's `effective.size`, but officecli
does not chain a run's effective size through the paragraph style's `w:rPr`. It was measuring
the tool, not the file, and nearly produced a false "the pipeline flattens" verdict against
XML that was byte-identical to the accepted build. A14 now checks something directly
observable: which `w:pStyle` values actually occur in `word/document.xml`.

---

## 2. Decisions already fixed — do not relitigate

### Script vs. prose

> **A block that must survive verbatim transcription belongs in a file. A block that is one
> command the agent runs and reads belongs in prose.**

Derived from the user's constraint: only move code to scripts when the agent *cannot* call it
as a fast command; if it is a fast command (officecli), teach it in the markdown instead.

Enforced by measurement: a model asked to paste the 230-line gate block instead retyped it,
dropped four checks including every WARN, then reported `MAP OK` on a map that wrapped every
heading in a body style.

### Style resolution — three tiers, modelled on mammoth.js

1. the map's `blockStyles` — what this template's analyst decided
2. `references/default-style-map.json` — data, filtered by what the template actually defines
3. neither → **WARN naming the block kind and every name tried**, then fall back to body

Sources: [mammoth.js](https://github.com/mwilliamson/mammoth.js/) (style map lives outside the
converter; shipped defaults overridable via `includeDefaultStyleMap: false`; "Unrecognised
paragraph style" messages rather than silent fallback) and MDN's feature-detection guidance
(probe capability, never match on identity — a name changes independently of what it does).

### Other fixed decisions

- **Lists use real Word numbering** (`numPr`), never typed `"• "` / `"1. "`. Measured after
  the change: 6 `numPr`, 0 hand-typed bullets.
- **PREFLIGHT before `batch`** — verify every style id exists before sending, because a bad
  id rolls back the whole batch with an unhelpful error.
- **Map stamp** (`compiled.body_sha` / `tool_sha`) proves the numbers came from the compiler
  rather than from a model's memory.

---

## 3. Work completed 2026-08-10 (T1–T8)

### T1 — the engine is wired

`building-docx-from-template/SKILL.md` rewritten around one invocation of `build_docx.py`,
with a table of every line the build prints and what it means. `agent/docx.md` must-rules
1/3/4 corrected; the maths limitation is now stated in the agent, the skill, the invariants
and the generated contract.

Verified by running the SETUP and BUILD blocks **verbatim** as an operator would. Doing that
found four things nothing else had:

1. **`section` and `after` were silently missing from the matcher.** Both are documented in
   `role-map.md` and both were implemented in the retired `apply_roles.lua`; the Python port
   had neither. A role reading `{block: Para, section: "^References"}` degenerated to *every
   paragraph* — 54 blocks on the Springer content, including the abstract and the whole
   introduction, exit code 0, every gate green. Now implemented, and **any unknown selector
   key is a STOP**, so the next dropped key cannot be silent.
2. **The matcher was block-major; the Lua was role-major.** `after` needs an earlier role's
   *last* match, which a single forward pass cannot know. Roles now resolve in a pre-pass,
   and `report()` asserts the pre-pass and the planner agree on block order rather than
   trusting a comment.
3. **`plan_blocks` passed `depth` where `base` belonged** — an image inside a blockquote
   resolved its path against an int.
4. **A role claiming a blockquote had its style dropped** while `ROLE` still reported the
   claim. The style is inherited by the quote's paragraphs now.

Also corrected: my own SKILL.md line saying `section_break_carriers` must equal the section
count. It is **sections − 1** — the last section's `sectPr` hangs off `<w:body>`, not off a
paragraph — so the doc would have made an operator reject a correct one-section build.

### T2 — new gate set, as `scripts/gates.py`

15 gates. Deleted with the reason recorded in `gates.md`: only **display equations**, which
cannot pass by construction now. Gates 7 and 8 were slated for deletion in the plan above and
**kept instead** — the check is engine-agnostic and `no dangling style references` is exactly
what caught the styleId bug. Table-style checking folded into it.

New: section signature, page geometry per section, OPC hygiene, metadata leak, `updateFields`,
image references resolve, images the build embedded are in the body, inline formatting
reached the document, build provenance (`tool_sha`), map provenance.

The image gate was wrong on its first run and the measurement said so: it compared media-part
counts, and the Springer template carries 13 of its own. Counting parts is meaningless when
the build strips the template's body on purpose. It checks references now.

### T3 — no pasted Python remains

```
grep -rn "python3 - " .opencode/skills/*/SKILL.md .opencode/skills/*/references/*.md  →  none
```

Five blocks became `verdict.py`, `cluster.py`, `vocabulary.py`, `make_contract.py`,
`gates.py`; the dead PREP step-2 block was deleted. `gates.md` 273 → 102 lines,
`building/SKILL.md` 319 → 190, `analyzing/SKILL.md` 319 → 245, `evidence.md` 154 → 68,
`style-vocabulary.md` 110 → 68.

`vocabulary.py` gained a candidate source while being extracted — the build's
`default-style-map.json` — and immediately found a **fourth** poisoned style on
`test_format_template` (`TableGrid`, theme-resolving to Calibri) that the pandoc-only
candidate list had never looked at.

### T4 — invariants amended

§6 reversed, with **both** incidents recorded so the next reversal has to argue with the
measurement. §2 scoped to styles the pipeline *creates*. §7 and §4 de-PREPped. §9 widened
past pandoc's vocabulary. §11 given the scope of its own evidence (weak local models on a
cold start) plus the note that prose carries the *reason* a check exists even when it cannot
carry enforcement. Maths added to the limitation list.

### T5 — the gold maps are not gold

The three fixture maps could not be recompiled, and the reasons matter more than the stamps:

| Template | What the compiler says |
|---|---|
| `test_format` | 4 of 6 selectors are **literal strings copied out of the template's own text** (`^BÁO CÁO CHUYÊN ĐỀ`, `^Nội dung`) — they answer the template and never real content. A 5th, `^Hình \d`, carries a **backslash**, which Lua cannot escape, so it matches nothing. |
| `style_format` | roles resolve correctly; 21 clusters carry real text and 4 are roles, with no `skipped` reason for the rest. |
| `no_style_format` | roles resolve correctly; 90 clusters carry real text against 4 roles. |

That is editorial work (step 5), not a mechanical migration, so the maps stay unstamped —
and the pipeline's position on that is already correct and enforced: the build WARNs, the
gate REJECTs. You may build with an unstamped map; you may not deliver.

Two real bugs surfaced on the way:

- **`lua_to_regex` had no negated classes.** `%S` is ordinary Lua; the port listed only the
  positive forms and STOPped the build on a valid pattern. Derived now, not listed.
- **`compile_map.py` read a dead dry-run as "every role matched zero"** and blamed the map,
  reporting three roles as `shadowed` — a diagnosis with no relation to what happened. A
  failed measurement is not a measurement of zero; it exits now.

And the dry-run itself was fixed: it ran `apply_roles.lua` while the build ran a *different*
implementation. It now runs `build_docx.py --roles-only`. A dry-run that does not share code
with the build validates the wrong thing — which is precisely how the missing `section`
selector survived validation.

### T6 — two grader assertions that could not fail

- **B7** compared counts against a `0.8` ratio. It now names which used style has no
  `declared/` file, and caught a real leading-space bug in the migration ledger on its first
  run (the skill's own `grep -oP` extraction is clean; my Python port of it was not).
- **B9** tested a `json.dumps` of the roles for a backslash — `dumps` escapes backslashes, so
  both its clauses tested the same thing and neither tested a pattern; a map with no roles
  passed. It reads the pattern strings now and reports `caption.pattern='^Hình \d'` on the
  gold map. **That assertion is what let that map be called gold.**

### T8 — the contact sheet, finally read

This is the item that had been outstanding since the sheet was first generated, and reading
it found two defects that **fifteen structural gates and a 13/16 grade all missed**:

1. **Every superscript was gone: 13 in the template, 0 in the output.** pandoc parses
   `<sup>1</sup>` into `RawInline` siblings, not a `Superscript` node, and the writer dropped
   raw inlines silently. Affiliation markers rendered as `Nguyen Thi Lan1`. The pandoc path
   had `sup_sub.lua` for exactly this; removing the writer removed the filter and nothing
   replaced it. **Fixed** — raw `<sup>/<sub>/<b>/<i>/<u>` now toggle run properties, any
   other raw inline WARNs by name, and a new gate compares the build's own `INLINE` count
   against the delivered file (9 planned, 9 found).
2. **No vertical spacing anywhere in the front matter**, where the template separates title,
   authors, affiliations, note, motto, abstract and keywords. Measured: the template holds
   that spacing as **direct formatting** (`spaceAfter=18.6pt` on the title, `11.4pt` on the
   authors, `0.15pt` between affiliation lines). The hand-written gold map's role styles
   carry only `size` and `bold`. **Not a build bug — the map's.** The freshly v3-compiled
   candidate carries `spaceAfter=18.6pt`, `indent`, `rightIndent`, `firstLineIndent`, so
   this is the same finding as T5 arriving from the other direction.

Invariant §8 exists for exactly this, and it was right: the structural ceiling is real, and
`visual_verification: none` is honest but it is not free.

## 4. Follow-up completed 2026-08-11

### The three fixture maps now compile, stamp, and pass the gates

Step 5 was done for each template and the editorial decision kept in the repo as
`experiments/templates/<stem>.pick.json` — the one hand-authored file in the analysis
pipeline, which had never been preserved for these fixtures. `experiments/skill-eval/scripts/
build_ledger.py` regenerates the evidence ledger from the template by running the skill's own
step 1-4 scripts, so the maps are reproducible rather than maintained by hand.

| Template | Roles | Clusters accounted for | Result |
|---|---:|---|---|
| `test_format` | 5 | 7 real-text | MAP OK · **GATE PASS** |
| `style_format` | 9 | 21 real-text | MAP OK · **GATE PASS** |
| `no_style_format` (Springer) | 10 | 70 real-text | MAP OK · **GATE PASS** |

All three had previously REJECTed. `test_format`'s delivered body now carries
`w:ind w:firstLine="567"` (28.35pt) and `w:jc="both"` — the template's real prose geometry,
which the old map lost entirely because four of its six roles pointed at `Normal`, the
template's own body style, making them no-ops.

Curating them surfaced five more defects, four in the tooling:

1. **The compiler could not let two roles share one new style.** A Vietnamese and an English
   keyword line are one typography and two claim records; the compiler emitted a duplicate
   style for each and rejected itself. Two roles may now share a style provided only one of
   them measures it — and a second role that *does* carry a conflicting `cluster` is a
   REJECT, because two measurements of one style is the ambiguity the map exists to remove.
2. **`skipped` could only name one cluster per reason.** The Springer template has 70
   real-text clusters and 59 of them are the instruction manual's own prose, one or two
   paragraphs each with its own hand-set indent. Fifty-nine copies of one sentence is noise
   pretending to be an audit, so a skip entry may now name a group (`clusters: [...]`). It
   still names every cluster, so nothing goes unlisted.
3. **`cluster.py` counted a whitespace-only paragraph as real text**, which forced a written
   reason for a cluster carrying nothing. Springer's real-text count fell 90 → 70.
4. **officecli refuses a negative indent** (`Invalid 'spacing' value '-0.2'`) and refuses it
   *inside a batch*, rolling the whole build back — Springer's every body cluster carries
   `indent=-0.2pt` from hand-formatting. OOXML allows it, so this is the writer's limit, not
   the format's. The compiler clamps to 0 with a WARN and keeps the original verbatim in
   `measured`, which keeps the map and the document in agreement so the role-styles gate
   still means something.
5. **The build hard-coded `Courier New` for inline `code`** — introducing a font the template
   may never have had, which is exactly what invariants §1 forbids. Caught by the
   font-provenance gate on `style_format_template`. The monospace face is now resolved from
   the template's own vocabulary, and when the template has none, inline code keeps the body
   font and the build says so.

Also fixed: the gates resolved `compile_map.py` by a project-root-relative path, so running
them from a build directory downgraded a perfectly verifiable stamp to "could not be
verified". They look beside the skill first now.

### Dead files

`ast_probe.lua` deleted — it belonged to the retired pandoc reference-doc probe and is
referenced only by the frozen eval snapshot and `experiments/retired-scripts/`, both
historical records. `apply_roles.lua` and `sup_sub.lua` kept and marked `RETIRED` in a header
comment: nothing runs them, but each records a measurement that is still the reason a
behaviour exists — `apply_roles.lua` is the reference implementation `build_docx.py` was
ported from and cites by name, and it is how the dropped `section`/`after` selectors were
diagnosed.

## 5. iteration-2 A/B — partial, 2026-08-11

Six subagents (three evals x two arms, Sonnet, the same runner model as iteration-1).
**Four of the six died on an API session limit**, so this is a partial result and is reported
as one. What completed: the `with_skill` arm of both build evals. What did not: all three
`without_skill` arms, and both arms of the analysis eval.

### The grader was corrected first, and BOTH iterations re-graded with it

Four assertions were measuring the wrong thing, and three of them failed the new pipeline for
doing exactly what it is documented to do:

| Assertion | Was | Is |
|---|---|---|
| A8 / A9 | literal LaTeX is a defect; every `$$` must become OMML | **impossible by construction** on the officecli writer, which cannot write OMML at all. Scoring a documented, deliberately chosen limitation as two defects deducts the same two points from a build that declared the loss and one that hid it. They now ask whether the loss is *on the record* |
| A14 | every role style the map declares must reach a paragraph | a role marked `required: false` legitimately matches nothing — a cover title in a chapter body, a figure caption in a chapter with no figures. Optional roles are exempt |
| A16 | `outputs/gates.txt` | the SKILL tees the verdict to `$W/gates.txt`, the build directory. Looking only in `outputs/` scored a run that *did* run the gates as one that had not |

iteration-1's documents were then re-graded with the corrected grader **against the maps of
their own time**, recovered from git into
`experiments/skill-eval/iteration-1/maps-as-of-iteration-1/`. Grading a 2026-08-10 document
against a 2026-08-11 map would score it for failing a contract that did not exist yet.

### Result

| Eval | iteration-1 with skill | iteration-1 without | iteration-2 with skill |
|---|:--:|:--:|:--:|
| 0 · cold-start build, 2-section template | 13/16 | 11/16 | **16/16** |
| 1 · flattening, direct-format template | 15/16 | 12/16 | **16/16** |
| 2 · analyse an unseen template | 8/10 | 1/10 | *(agent died)* |

Both completed arms score **16/16 with zero failures**. What iteration-1 failed is precisely
what the migration was for:

- **A15 page geometry** — the template has two sections and the delivered document had one.
  The section collapse, visible in the evidence line of a run that otherwise looked fine.
- **A13 `updateFields`** — never set by the pandoc path, so the TOC renders stale.
- **A14** — role styles declared and never applied: flattening.

### What this does and does not establish

It establishes that an agent reading the rewritten skills cold produces a document that
passes every assertion, on both build cases, without the author's hand on it. The eval-1
agent also read the contact sheet unprompted and reported a real finding the gates cannot
see: the two Appendix H3 headings render as plain body text, because the template defines no
`Heading3` at all — WARNed loudly by the build, not silent.

It does **not** establish a fresh control. The iteration-2 baseline arms never ran, so the
"without" column is iteration-1's. That number should hold — the control arm is forbidden to
read the skills, so nothing this migration changed can touch it — but that is an argument,
not a measurement, and the arms should be re-run when the session budget allows. The analysis
eval has no iteration-2 data at all.

## 5b. End-to-end check of the analysis skill, 2026-08-11

Steps 1-7 run in one sequence on `style_format_template.docx`: ledger built, `MAP OK`,
`CONTRACT OK` (117 lines). This was the first time `make_contract.py` had been seen to
SUCCEED rather than refuse, and it found one more bug in shipped code:

**`vocabulary.py` read the template's font list with `^\s{2}` under `re.M`.** The block it
searches begins with a newline, `^` also matches at position 0, so `\s{2}` ate the newline
plus one space and the FIRST font came back as `" Times New Roman"` — a leading space that
can never match a declared font string. The template's own most-used font was therefore
unmatchable, and three styles were reported POISONED for declaring it. Fixed to `^ {2}` with
a strip; the vocabulary now reads `Calibri, Times New Roman` and the remaining POISONED
findings (`Times`, `Angsana`, `Aptos Display`, `Cambria`) are genuine — fonts this template
declares and never uses.

Third occurrence of this exact hazard in this project: porting a line-oriented `grep -oP` to
a multiline Python regex. The skill's own shell blocks are not affected; only the Python
ports were.

**Still unverified:** the analysis skill has never been driven end-to-end by a cold-start
agent in its rewritten form — the sequence above was run by hand. Both arms of eval-2 died.

## 6. Repository hygiene — DONE 2026-08-17

Seven superseded files were removed from the project root. **Nothing was lost: every one of
them is in git history**, so any measurement they carry is still retrievable with

```
git show 1a4b912:KIEN_TRUC_SKILLS_HIEN_TAI.md
git log --diff-filter=D --oneline -- '*.md'      # find the rest
```

The three that were never tracked were committed first (`1a4b912`) for exactly that reason,
then deleted alongside the four that already were:

| removed | why |
|---|---|
| `KIEN_TRUC_SKILLS_HIEN_TAI.md` | titled "current state", describes the pipeline this migration replaced |
| `KIEN_TRUC_SKILLS_SAU_THAY_DOI.md` | plans changes to that same replaced pipeline |
| `RA_SOAT_NHAT_QUAN_DOCX.md` | mid-migration snapshot; its §7-8 is superseded by this file, its work table is done |
| `SKILLS_CONVERSION_PLAN.md`, `SKILLS_CONVERSION_REPORT.md`, `OPEN_ITEM_2_DECISION.md`, `DOCX_AGENT_SYNC_PENDING.md` | the script-era design that no longer ships |

References to these titles survive in this file, in `SKILLS_IMPROVEMENT_BACKLOG.md` and in
`SKILLS_V2_ARCHITECTURE.md`. They are deliberately left as-is: they cite what those documents
*concluded*, which the git objects still hold. Read them as citations, not as live paths.

**Deliberately kept**, though older than this file: `SKILLS_V2_VERIFICATION.md`,
`SKILLS_V2_ARCHITECTURE.md` and `SKILLS_IMPROVEMENT_BACKLOG.md` are the fault-injection record
for the map checks — the only account of why each check exists, and the memory
`docx-map-check-verification` points at all three by name. `SKILLS_V2_PRIOR_ART.md` (industry
survey) and `PHAN_TICH_SKILL_CHUYEN_GIA_DOCX.md` (comparison against `experts/`) do not rot.

For the architecture as actually installed, prefer `DOCX_SKILLS_ARCHITECTURE.md` and
`DOCX_SKILLS_SCRIPTS.md`, both written 2026-08-16/17 from the shipped code.
