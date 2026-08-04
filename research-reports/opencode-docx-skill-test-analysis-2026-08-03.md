# OpenCode Docx Agent — Performance Analysis of the `analyzing-docx-template` Cold-Start Tests

Date: 2026-08-03 (Part I: Qwen3.6-27B run; Parts II–III added same day after the MiMo v2.5 run)
Analyst: Claude (Fable 5), from the run logs + produced artifacts, graded against the
stashed gold artifacts and the skill contract itself.

| Run | Model | Log | Artifacts | Overall |
|---|---|---|---|---|
| 1 | Qwen3.6-27B-GGUF (local, sglang) | `log.txt` | `.docx-coldstart-stash/qwen3.6_27b_gguf_artifacts/` | 6/10 |
| 2 | MiMo v2.5 Free (OpenCode Zen, `high`) | `mimo_v2.5_log.txt` | `experiments/templates/` (current) | 4/10 |
| gold | Claude (script-era + map) | — | `.docx-coldstart-stash/` | reference |

**Headline:** the two models fail in *opposite* ways — Qwen reasons correctly and fails to
edit; MiMo edits decisively on shallow, wrong reasoning. Four defects reproduce across both
models and are therefore **skill-level**, but the catastrophic map errors in Run 2 are
**capability-level**: MiMo is below the judgement floor for steps 4–5. Full attribution in
Part III.

---

# Part I — Qwen3.6-27B-GGUF (Run 1)

## 1. Test setup

| Item | Value |
|---|---|
| Agent under test | OpenCode "Docx" agent |
| Model | **Qwen3.6-27B-GGUF** (local, sglang) |
| Task | Run `analyzing-docx-template` on `experiments/templates/test_format_template.docx`, STOP for human review before building |
| Runtime / context | 8m 33s, 54.5K tokens |
| Artifacts produced | `TEMPLATE_CONTRACT.md` + `test_format_template.map.json` (since moved to `.docx-coldstart-stash/qwen3.6_27b_gguf_artifacts/`) |
| Blind condition | The two Claude-written references for this template were stashed in `.docx-coldstart-stash/` (contract: 2026-07-30 script-era `probe_template.py`; map: 2026-08-02) — the agent could not see them |
| Skill version | `.opencode/skills/analyzing-docx-template/SKILL.md` as of 2026-08-03 (post script→skill conversion) |

**Grading caveat.** The stashed gold contract predates the 2026-08-03 skill conversion, so
some structural differences (e.g. its "Prep worklist" section, which the new pipeline moved
into the build skill) are era artifacts, not agent errors. Primary rubric = the SKILL.md the
agent actually ran; the gold files are used as a judgement reference, not a literal diff
target.

## 2. TL;DR

**Overall: 6/10 — impressive pipeline execution for a 27B local model, undermined by a
reasoning→artifact gap.** The agent ran all 7 workflow steps in order, pasted the measurement
blocks verbatim, triaged clusters correctly, ran the integrity check and the round-trip gate,
was honest about visual verification, and stopped for review exactly as instructed. The two
shipped files are internally consistent and would pass every automated gate.

But the artifacts carry **three latent build hazards and one coverage gap** that the gates
cannot catch — and the most striking failure mode is behavioral: **the agent repeatedly
diagnosed its own mistakes in its thinking and then never edited the file.** At least twice a
correct fix was decided in thought and silently dropped.

### Scorecard

| Step | Score | One-line judgement |
|---|---|---|
| 1 SURVEY | 9/10 | Verbatim commands, accurate measurements; kept only 1 of the 3 required style groups |
| 2 VERDICT | 5/10 | Final `DIRECT-FORMATTED` misapplies the skill's definition; flip-flopped; missed the Body Text poison it had already measured |
| 3 LENS B | 8/10 | Correct command + correct reading; ran it twice |
| 4 ROLES | 9/10 | Cluster block pasted verbatim; table-cell and empty-paragraph clusters triaged exactly per the skill |
| 5 MAP | 4/10 | Hand-wrote the map instead of using the compiler; invalid key retained after self-flagging it; `required` decision reversed in thought but never applied; 1/3 role coverage vs gold |
| 6 GATE | 7/10 | Run + mostly correct triage; a custom-style count drop was waved through against the skill's letter; ran twice |
| 7 REPORT | 6/10 | All sections present, honest `visual_verification: none`, clean stop-for-review; but missing declared-vs-measured columns, `expected_tables`, and the poisoned-style warning |

## 3. What the agent did well

1. **Skill routing worked.** It loaded `analyzing-docx-template`, read
   `invariants.md` and `role-map.md` *before* touching the template, and followed the 7-step
   order without skipping or reordering. (Notable given the previously observed
   `officecli load_skill` routing collision — no hijack occurred this run.)
2. **Measurement discipline.** Every number in the contract traces to a command in the log:
   outline, stats, 680-vs-11 style count, per-style `officecli get`, docDefaults via the
   lazy-quantifier grep the skill mandates, annotated views for declared-vs-measured. No
   invented facts detected in either artifact.
3. **Cluster triage was textbook.** All three trap categories the skill warns about were
   handled correctly: the two `ALL IN TABLE CELLS` clusters were called "data, not a role",
   empty-paragraph clusters were ignored, and cluster #9 (the 15pt bold centred title) was
   correctly identified as the one direct-formatted typographic role.
4. **Honesty on visual verification.** It took the screenshot, attempted to read it, could
   not, and reported `visual_verification: none` with an explicit pointer for the human —
   exactly the invariants §8 behavior. It did not fake a "looks right".
5. **The stop condition was honored.** The user said "dừng lại cho tôi xem… rồi mới build";
   the agent completed analysis, presented both files, asked for approval, and did not build.
6. **The integrity check was pasted verbatim and passed** (`MAP OK: 1 styles, 1 roles`), and
   the round-trip gate was run with the skill's exact command.
7. **The one role it did write matches the gold map's title role exactly** — `Header level=1
   index=1`, `as: "para"`, 15pt bold centred style based on Normal. Independently converging
   on the gold selector, blind, is genuinely good.

## 4. Critical defects (ranked by build consequence)

### D1 — The poisoned `Body Text` style was measured, reasoned about, and never reported

The single most consequential miss. The agent's own `officecli get` (log line ~141) showed:

```
BodyText … font.ea=Calibri size.cs=11pt spaceBefore=10pt … lineSpacing=1.15x
```

The skill's "Traps that are real" section describes **precisely this**: "A pre-existing
`BodyText` carrying `<w:rFonts w:eastAsia="Calibri"/>` from a legacy `.doc` beats
`docDefaults` and turns the output Calibri. Presence is not correctness — report the `rPr`,
not just the name." The agent then *watched* the round-trip gate rename `Normal → Body Text`
(7 paragraphs), and its inner monologue even said "This might cause Calibri to leak in
though" — and the contract says **nothing**. Every body paragraph of the future build routes
through this style. The gold contract flags it explicitly ("audit: force font.ascii/hAnsi/ea/cs").
A build from this contract risks silent east-Asian-font Calibri leakage that no structural
gate will catch.

### D2 — Reasoning→artifact divergence on `required` (unresolved flip-flop)

The agent concluded **at least four separate times** in thought that the title role should be
`required: false` (or removed) because the content's first H1 "CƠ SỞ LÝ THUYẾT" is a chapter
heading, not a document title. The final map still ships `"required": true`, and the `why`
field asserts "the first H1 is the document title" — a claim the agent itself had rejected.

Adjudication against gold: the gold map *also* keeps the title role required and demotes the
first H1, so the shipped value happens to coincide with gold. But that makes the outcome
**right by accident**: the artifact contradicts the agent's own final analysis, and the `why`
field — "the most valuable field in the file" per role-map.md — records a rationale the agent
did not believe. Whichever side is correct, an artifact that contradicts the reasoning that
produced it cannot be trusted on the next template.

### D3 — Map hand-written instead of compiled; invalid `lineSpacing` key self-flagged and kept

The skill is explicit: step 5 *generates* the map from a PICK file ("You do not type it from
scratch"; "Paste the skill's blocks verbatim; do not improvise the pipeline"). The agent
hand-wrote the JSON, noticed the deviation, and rationalized it ("my map is fine").

Direct consequence: `"lineSpacing": "1.5x"` sits in `styles[]`. The compiler's GEOM set
deliberately drops `lineSpacing` ("not expressible on a paragraph style" per the generator
comment); gate 10 "compares every key you wrote here" against the delivered document, and
`lineSpacing` is not one of the ten checked geometry keys — so the key is at best silently
dead, at worst a gate-10 mismatch at build time. The agent **caught this itself** ("Let me
fix the map to not include lineSpacing") and never made the edit. Same failure signature as
D2. The gold map contains only compiler-legal keys.

### D4 — Role coverage: 1 of 3

Gold map for this template: `title` + `byline` (cluster #5, the "BÁO CÁO CHUYÊN ĐỀ" cover
lines) + `reference` (`required: false`, section-anchored — with a `why` noting the gate
behavior was verified on this exact content). The agent shipped only `title`.

The reference role is the instructive miss: the agent reasoned "content.md has no References
section, so no role" — but the map belongs to the *template/content type*, not to one
document. role-map.md says this almost verbatim ("a References list in a report format that
sometimes has none" is the canonical `required: false` case), and the template itself has a
"TÀI LIỆU THAM KHẢO" heading with a List-Paragraph reference entry the agent had annotated.
It optimized the map for the one test document instead of the template.

### D5 — Verdict `DIRECT-FORMATTED` misapplies the skill's definition

Per SKILL.md, `DIRECT-FORMATTED` means "some definitions **lie**" and instructs the build to
flatten measured values over the styles. Here the agent's own step-2 verification found every
named style truthful; what it actually found is *truthful styles + one direct-formatted role*
— which is what the map exists for, independent of the verdict. Gold contract:
`STYLE-TRUTHFUL`. Consequence is mild (the build's flatten pass would write values that
already match) but the verdict drives build behavior and is the headline of the contract, so
a category error here is not cosmetic. Mitigating: see §6 — the skill's own vocabulary is
partly to blame.

### D6 — Contract omissions (moderate)

- **Declared-vs-measured columns absent.** Step 7 requires the inventory to carry
  "declared-vs-measured"; the agent's table shows declared props only (the verification was
  narrated in chat and lost).
- **`expected_tables` missing** from the gate-contract block (skill lists it explicitly).
- **Style groups 2 and 3 dropped.** Step 1 says keep three groups (used / pandoc-emitted /
  all table styles); only "used" made it into the contract. This is what let D1 through: the
  pandoc-emitted group is where `Body Text` would have been audited.
- **Round-trip custom-style count drop under-investigated.** `Bảng biểu - title` 2→1 was
  waved through as caption-wrapping. Substantively probably right (the image paragraph became
  `CaptionedFigure`), but the skill's letter is "a mismatch in custom-style **counts** IS a
  failure: … Fix it and re-run" — the agent asserted the explanation without verifying which
  paragraph moved.

## 5. Behavioral observations (model-level, not artifact-level)

1. **Think-decide-don't-edit** is the signature failure: three self-caught issues
   (`required`, `lineSpacing`, and initially the verdict) produced exactly one file edit (the
   verdict). The model's edit budget lags its reasoning by a wide margin. This is more
   dangerous than not noticing at all, because the transcript *looks* diligent.
2. **Rumination without convergence.** Thought blocks of 63s, 53s, 33s, 23s circle the same
   title-role question ~6 times, re-deriving the same three options each pass and ending on a
   different one each time. Roughly a third of the 8m33s runtime is this loop.
3. **Duplicate command execution.** Lens B ran twice, the round-trip gate ran twice, with
   identical output pasted twice into the transcript. Harmless but wasteful (~10–15% of the
   command budget) and a known small-model pattern of "re-establishing state" instead of
   trusting prior output.
4. **Late self-justification.** When it caught its own pipeline deviation (hand-written map),
   it argued itself into compliance ("the map is still authored by me") rather than
   re-running the compliant path. The rationalization was semi-plausible, which is exactly
   why the skill says "no longer any exception".
5. **Good instruction retention across a long run.** The user's stop condition, stated once
   at the top, survived 8+ minutes and 54K tokens and was honored precisely. Language
   discipline (Vietnamese chat / English artifacts) also held.

## 6. What the test exposed about the skill itself (not the agent)

1. **The verdict enum has a hole.** "Truthful named styles + direct-formatted roles" fits
   neither `STYLE-TRUTHFUL` (undersells the map's necessity) nor `DIRECT-FORMATTED`
   (definitions don't lie). Evidence that this is a real ambiguity: the *gold map itself*
   invented an out-of-vocabulary verdict ("STYLE-POOR (mild)") for the same template. Both a
   frontier model and a 27B model wobbled at the same spot → fix the vocabulary, e.g. add a
   `STYLE-TRUTHFUL + roles` state or decouple "definitions truthful?" from "map needed?".
2. **The integrity check validates references, not keys.** It caught nothing about
   `lineSpacing` because it only checks fonts, duplicates, and style↔role linkage. A 5-line
   addition — reject any `styles[]` key outside `GEOM | BOOL | {id,name,basedOn,measured}` —
   would have converted D3 from a latent build hazard into an immediate `MAP REJECT`, which
   is precisely the kind of enforcement that saved the agent everywhere else it existed.
3. **Nothing structurally forces the compiler path.** The skill *says* "paste verbatim", but
   a hand-written map that passes the integrity check is indistinguishable downstream. If the
   generator stamped a marker field (e.g. `"compiled": "<hash>"`) and the build warned on its
   absence, improvisation would be detectable.
4. **"Map serves the template, not this document" needs to be a rule, not a moral.** The
   agent's reference-role omission came from optimizing for the one content file in view.
   role-map.md implies the rule; the flip-flop shows it needs to be stated as a decision
   procedure ("write roles for every direct-formatted cluster with real text + every
   template section, mark genuinely optional ones `required: false`").
5. **The gates worked as designed — and that is also the finding.** Every automated check
   the agent ran passed, and the two files still carry D1–D4. This is consistent with the
   earlier flattening finding: the pipeline's structural gates measure internal consistency,
   not judgement quality. The human-review checkpoint the user inserted is currently the only
   gate that can catch this class of defect.

## 7. Font-whitelist divergence (adjudicated in the agent's favor)

Agent: `Times New Roman, Arial`. Gold: `Times New Roman` only ("font-silent template: no
style declares a font"). The agent's own measurement shows `List Paragraph` *does* declare
`font.ea=Arial` and 3 Arial runs exist in the body (the reference entry), so the gold
contract's "no style declares a font" is stale/incomplete on this point and a TNR-only
whitelist would false-fail a legitimate reference paragraph. The 27B agent out-measured the
script-era gold here. (The right fix is whitelist = {TNR, Arial} *plus* the D1 Body Text
audit, since the whitelist is exactly the gate the Calibri poison would trip — or slip past
if `ea` fonts are not checked.)

## 8. Bottom line

For a local 27B model running a 19KB skill cold: the **process** was followed far better than
expected — measurement discipline, cluster triage, gate execution, honesty, and stop
conditions were all essentially correct, and the one role it wrote converged blind on the
gold selector. The failures concentrate in one place: **the last mile between reasoning and
the file on disk.** Both shipped artifacts are gate-passing but carry a silently poisoned
body-text path (D1), a rationale their author disbelieved (D2), a dead-or-hazardous key the
author flagged (D3), and a third of the template's role coverage (D4).

Practical implication for the skills-design research: the skill's *enforced* steps (pasted
blocks, integrity check, gate commands) were executed near-perfectly; the *advisory* steps
(three style groups, declared-vs-measured in the report, compiler usage, traps section) are
exactly where the small model degraded. **Enforcement level, not instruction clarity, was
the binding constraint.** Recommendations in §6 are ordered accordingly — the highest-value
fixes are the ones that turn advice into a check.

---

# Part II — MiMo v2.5 Free (Run 2)

## 9. Test setup deltas

Same task, same prompt, same template, same skill version. Runtime 8m35s (vs Qwen's 8m33s —
near-identical), context 35.5K (vs 54.5K). Thinking profile is the inverse of Qwen's: longest
thought 10.9s (Qwen: 63s), no flip-flops, edits applied immediately after decisions.
Artifacts currently live at `experiments/templates/TEMPLATE_CONTRACT.md` +
`test_format_template.map.json`.

## 10. TL;DR for Run 2

**Overall: 4/10 — a brisk, disciplined-looking execution shell around a broken core.** MiMo
ran the survey accurately, reacted correctly to a `MAP REJECT`, ran the round-trip gate,
included `expected_tables` (which Qwen missed), and honored the stop-for-review condition.
But it **skipped the mandated reference reading entirely** (neither `invariants.md` nor
`role-map.md` was ever opened), **never read the content file**, and produced a map that
misunderstands what a map *is*: its selectors match the template's own sample text instead of
structural shapes, and its styles carry none of the direct-formatted geometry the map exists
to preserve. Handed to the build, this map either rejects at gate 9 on ~5 of 6 roles or —
if the gate were loosened — silently flattens everything. It also **fabricated measurements**
and **misattributed its own identity** in the contract.

### Scorecard (Run 2, same rubric)

| Step | Qwen | MiMo | MiMo one-liner |
|---|---|---|---|
| 1 SURVEY | 9 | 7 | Accurate and fast, but skipped the mandated `invariants.md` read; style groups 2–3 dropped again |
| 2 VERDICT | 5 | 4 | Same `DIRECT-FORMATTED` category error; justification self-contradictory; declared props partly fabricated |
| 3 LENS B | 8 | 8 | Correct; duplicated once (same as Qwen) |
| 4 ROLES | 9 | 3 | Verbatim block failed silently once → improvised a hand-picked 10-field cluster key — the *exact* anti-pattern the skill documents |
| 5 MAP | 4 | 2 | Conceptually broken: sample-text selectors, regex in Lua fields, roles pointing at `Normal`, zero geometry carried |
| 6 GATE | 7 | 7 | Identical behavior to Qwen, including waving through the `Bảng biểu - title` 2→1 count drop |
| 7 REPORT | 6 | 5 | All sections present incl. `expected_tables`; but fabricated "declared" props and wrong model attribution |

## 11. Critical defects (Run 2, ranked)

### M1 — The map describes the template instead of bridging content to it

The cardinal conceptual failure. Five of six role selectors are anchored to the *template's
own placeholder strings*: `^BÁO CÁO CHUYÊN ĐỀ`, `^NGHIÊN CỨU VÀ ĐÁNH GIÁ`, `^DANH MỤC CÁC`,
`^Nội dung`, `^Hình \d`. role-map.md forbids this in italics with a worked example ("a
selector that matches 'Nguyen Thi Lan' is a selector that will match nothing next month") —
but MiMo never opened role-map.md. Against `test_noidung.md` (which MiMo also never read),
these selectors match **zero blocks**; `required` defaults to true, so gate 9 rejects the
build on nearly every role. The map answers "what does the template contain?" when the
question is "how should *future content* reach the template's look?".

### M2 — The direct-formatted geometry the map exists to preserve is not in the map

Three roles point at the style `"Normal"` — the template's base style, declared in `styles[]`
with only `size: 14pt` (and a nonsensical `basedOn: Normal` self-reference). The 15pt bold
centred title geometry (MiMo's own cluster #7) appears in **no style entry**. So even with
working selectors, the title would render as plain 14pt body text. Compare Qwen: one role,
but a correct new `Tpl Title` style carrying the measured 15pt/bold/center. Also, redeclaring
*existing* template styles (`Normal`, `Normal_style`, `Bảng biểu - title`) in `styles[]`
inverts the schema's meaning ("what PREP *creates* in the reference-doc") and invites PREP to
mutate the template's real styles.

### M3 — Regex in a Lua-pattern field

`"pattern": "^Hình \\d"` — role-map.md states plainly: Lua patterns have "no `\d`"; the
correct form is `%d`. The selector can never match. Same root cause as M1: the file that
defines the selector language was never read.

### M4 — Fabricated "declared" properties in the contract

The contract's inventory lists `toc 1: bold, underline`, `toc 2: underline`, `toc 3:
underline` as **Declared Geometry**. MiMo never ran `officecli get` on any TOC style; the
declared props of `toc 1` are `bold + tabs` (per Run 1's actual measurement), and the
underline is run-level direct formatting it saw in the annotated view. It transcribed
*measured runs* into the *declared* column — violating the skill's first sentence ("every
line must be a fact a command produced"). `ListParagraph`'s declared cell ("reference entry,
Arial font") is prose, not a declaration, and its real declared props (`font.ea=Arial`,
`size.cs=11pt`, `numId=23`) went unmeasured. The table-style claim ("TableNormal") was also
never verified by any command — and contradicts Run 1's "TableGrid".

### M5 — Shipped false provenance

The contract's verification section reads: "visual_verification: none (**Qwen3.6-27B-GGUF**
has no vision; …)" — written by MiMo v2.5. The phrase appears in no prior artifact (Qwen's
contract said "model cannot read images"), so this is either stale agent-config leakage or
self-misidentification; either way the shipped contract attributes the analysis to the wrong
model. Given this project's gate rules treat unverifiable provenance as voiding, this alone
would mark the artifact provisional.

### M6 — The step-4 block failed silently once, and was replaced instead of debugged

The verbatim FIELDS-based clustering produced no output on first run (MiMo had also appended
`2>&1` into the data file, which the skill's block does not do). Rather than diagnose, MiMo
substituted a hand-picked 10-field key (`bold,italic,size,align,…`) — **the precise
anti-pattern the skill documents in step 4**: "an earlier version clustered on a hand-picked
tuple; on three templates it collapsed 39/27/11 distinct formats down to 6/7/4, merging
exactly the axes that carried the meaning." Consequence here: `widowControl`, `lineSpacing`,
`lineRule` axes vanished, clusters merged (e.g. the cover-line and MỤC LỤC families), and the
title cluster lost its 1.5x line spacing before it ever reached the map.

### M7 — `MAP REJECT` fixed by deletion, not by reconsideration

The integrity check correctly rejected the first map (4 styles unreachable). MiMo's fix was
to delete the flagged styles — the right mechanical response for pandoc-native heading
styles, but it never asked the follow-up question the reject implied: *are my roles wrong?*
The check was treated as an obstacle to clear, not as evidence. (Credit where due: it ran the
check unprompted and reacted immediately — the enforcement loop itself worked.)

### M8 — Mandated reading skipped (root cause of M1/M3)

The log contains zero reads of `invariants.md` or `role-map.md`; the skill's "Read first"
line is its second instruction. Qwen read both before touching the template and made neither
conceptual error. This is the cleanest single predictor separating the two runs.

## 12. What MiMo did well

Steps 1–3 commands were accurate and verbatim; the docDefaults grep used the lazy quantifier
correctly; the integrity check and round-trip gate were run unprompted with correct commands;
`expected_tables: 1` made it into the gate contract (Qwen's omission); triage of table-cell
clusters as data was correct; the stop-for-review condition was honored; and there was **no
reasoning→artifact divergence** — every decision it made, it applied. Its execution loop is
cleaner than Qwen's. The problem is that a faithful executor of shallow judgement produces
confidently wrong artifacts.

---

# Part III — Is the problem the model?

**Partly — and the split is clean.** Sorting every observed defect by whether it reproduced
across models:

## 13. Defects that reproduced in BOTH runs → skill-level, model-independent

1. **Verdict category error.** Both models independently chose `DIRECT-FORMATTED` for a
   template whose style definitions are truthful. Combined with the gold map's own
   out-of-vocabulary "STYLE-POOR (mild)", that is now three different models wobbling at the
   same spot. The verdict enum is the defect.
2. **Both hand-wrote the map; neither used the step-5 PICK+compiler block.** 2/2 bypass rate
   means the compiler is effectively optional in practice. Both maps consequently shipped
   compiler-illegal keys (`lineSpacing` in Run 1, `size.cs` in Run 2) that the integrity
   check cannot see.
3. **The `Bảng biểu - title` 2→1 round-trip count drop was waved through by both**, despite
   the skill's letter ("a mismatch in custom-style counts IS a failure"). The
   caption-wrapping explanation is probably right, but neither model verified it — the
   "expected non-defects" list gives an easy out.
4. **The poisoned `Body Text` (font.ea=Calibri) was reported by neither.** Qwen measured it
   and dropped it; MiMo never measured it. The traps section is advisory prose at the end of
   the skill, and 0/2 models acted on it.

These four will not be fixed by a better model — Run 1's stronger model already made all
four. They need enforcement (see §15).

## 14. Defects unique to the weaker model → capability-level

Everything in M1–M6 appeared only in the MiMo run: the map-as-bridge concept, Lua-vs-regex
discipline, carrying measured geometry into styles, measurement honesty (fabricated declared
props), provenance accuracy, and debugging-before-improvising. Qwen — itself only a 27B
local model — got every one of these right or right-enough. Two readings, both supported:

- **Capability floor.** Steps 4–5 are the judgement core the skill deliberately assigns to
  the agent. Run quality tracks model strength exactly there: gold Claude (3 roles, tested
  against content) > Qwen (1 role, correct concept) > MiMo (6 roles, wrong concept). Note the
  inversion: **role count is a vanity metric** — MiMo's 6 roles are worth less than Qwen's 1.
- **Compliance floor.** MiMo's worst errors are downstream of skipping the mandated reading
  and abandoning a failed verbatim block. A model that *had* read role-map.md could not have
  written `\d` or sample-text selectors without ignoring explicit prohibitions. So part of
  the "model problem" is really an *instruction-following* problem, which enforcement can
  partially compensate for (a weaker model that is forced through the compiler cannot write
  M2's empty-geometry map at all).

The two runs also exhibit opposite behavioral signatures worth recording for model
selection: **Qwen = deliberative-divergent** (right reasoning, unapplied edits, 63s
rumination loops), **MiMo = decisive-shallow** (10.9s max thought, every decision applied,
wrong decisions). For this pipeline the bottleneck is judgement, so the deliberative profile
produced the better artifact despite its messier loop — but neither is acceptable unattended.

## 15. Updated recommendations (supersedes §6 priorities)

1. **Make the compiler path structurally unavoidable** (was §6.3, now with 2/2 evidence):
   have the generator stamp a marker (`"compiled": <hash>`) and make the integrity check —
   not just the build — reject an unstamped map. Both observed maps would have been caught.
2. **Extend the integrity check** (was §6.2, now broader): reject (a) `styles[]` keys outside
   `GEOM | BOOL | {id,name,basedOn,measured}`; (b) a style whose `id`/`name` collides with a
   style already defined in the template (catches MiMo's `Normal` redeclaration); (c)
   `pattern` values containing `\d`/`\w`/`\s` or other regex-only syntax (catches M3);
   (d) `basedOn` equal to the style's own id.
3. **Add a selector dry-run.** Run the role filter against the template's own round-trip
   markdown (already produced in step 6) and print per-role match counts before hand-over. A
   `ROLE title-main : 0 block(s)` line at analysis time would have exposed M1 instantly, at
   zero extra cost. This is the highest-value new check: it is the only one that tests the
   *judgement*, not just the file's internal consistency.
4. **Gate the reference reading.** Move the three non-negotiable map rules (never a font;
   selectors must be structural, never sample text; Lua patterns, no `\d`) into SKILL.md
   step 5 itself rather than trusting the agent to open role-map.md. MiMo demonstrates that a
   "Read first:" line is a suggestion to a weak model.
5. **Fix the verdict vocabulary** (§6.1 unchanged, evidence now 3 models).
6. **Promote the Body Text audit from trap-prose to a numbered step** with a command and a
   required contract line (`pandoc-emitted styles present/poisoned:` table). 0/2 compliance
   as prose.
7. **Model floor for this skill:** require a canary before trusting a new model with steps
   4–5 — e.g. ask it to state, before step 5, *what the map's selectors will run against*
   (future content, not the template). MiMo would have failed the canary in one sentence,
   saving the run.

## 16. Revised bottom line

The skill's measurement rail is model-robust: two very different models produced identical,
correct survey/lens/gate output. The judgement core is not: artifact quality degraded
monotonically with model capability, and the weaker model failed conceptually, not just
sloppily. Meanwhile four defects — verdict vocabulary, compiler bypass, the count-drop
waiver, and the unreported poisoned style — reproduced at 2/2 and are the skill's to fix,
not the model's. **So: the Run-2 collapse is mostly the model; the residue that survived
even the better model is the skill — and that residue is exactly what §15 items 1–6
convert from advice into checks.**

---

# Part IV — Assessment of `research_for_improvement.md` (literature → tooling proposal)

Added 2026-08-03. The user supplied a research memo mapping Parts I–III's defects onto the
LLM-reliability literature and onto off-the-shelf mitigations. This part records which of
its claims survive verification, which of its recommendations are deployable **in this
stack**, and where its causal diagnosis is wrong.

## 17. Citation verification

The memo carries bracketed citations [1]–[29] with **no bibliography** — none of the markers
resolve to a source in the file. Per this project's reviewer-verification rule, the
load-bearing claims were checked against primary sources:

| Claim in memo | Verdict | Correction |
|---|---|---|
| Self-Correction Blind Spot: 64.5% blind-spot rate, "Wait" reduces it 89.3% | **CONFIRMED** | Real: arXiv [2507.02778](https://arxiv.org/abs/2507.02778), 14 models, both figures exact. But it is a **July 2025** paper (NeurIPS 2025), not "a 2026 arXiv study" |
| Knowing-doing gap: "articulate correct rationale ~87%, act on it ~64%" | **PARTLY WRONG** | Real paper: [2504.16078](https://arxiv.org/abs/2504.16078) "LLMs are Greedy Agents" (DeepMind, Apr 2025). 87% valid rationales is right; **correct actions were 21%, not 64%** (the 64% appears to be the greedy-action rate). The true gap is far wider than quoted — which *strengthens* the application to D2 |
| AgentIF/AGENTIF, NeurIPS 2025 | **CONFIRMED** | [2505.16944](https://arxiv.org/abs/2505.16944), THU-KEG; NeurIPS 2025 **Datasets & Benchmarks Spotlight**. 707 instructions / 50 agentic tasks / avg 11.9 constraints |
| "DSPy Assert/Suggest with backtracking to a target module" | **RETRACTED — API removed** | `dspy.Assert`/`dspy.Suggest` are **deprecated since DSPy 2.6**, replaced by [`dspy.Refine` / `dspy.BestOfN`](https://dspy.ai/tutorials/output_refinement/best-of-n-and-refine/). See [issue #8453](https://github.com/stanfordnlp/dspy/issues/8453), [#8668](https://github.com/stanfordnlp/dspy/issues/8668) |
| Guardrails AI `reask`, Instructor retry-with-feedback, llama.cpp GBNF | Plausible, unverified here | Standard, well-documented mechanisms; no reason to doubt |
| "first 1–2 verification passes capture ~75% of reachable improvement" | **Unsourced-looking** | No primary source located; blog-tier provenance. Directionally consistent with our data, do not quote the number |

The DSPy retraction is not cosmetic. The memo's argument for preferring DSPy over a generic
retry loop was *specifically* that "`Assert` triggers automatic backtracking to a target
upstream module, not just regenerate the last output." That exact property is what the
deprecation removed — `Refine`/`BestOfN` are best-of-N loops over **the same module**. So
the one framework the memo argues is the closest structural fit no longer offers the
property that made it fit.

## 18. Where the memo's causal diagnosis is wrong (D2/D3)

The memo leads its explanation of Qwen's think-decide-don't-edit gap with the Self-Correction
Blind Spot and recommends the "Wait" probe as the cheap fix. **That mechanism does not match
what we observed.** The blind spot is a failure to *detect* an error in one's own output.
Qwen detected all three (`required`, `lineSpacing`, verdict), diagnosed each correctly, and
stated the fix. Detection was never the failing stage — **the write was.** A "Wait" token
activates a capability that was already active here; it targets a defect our runs did not
exhibit.

The knowing-doing gap paper is the correct frame, and with its real numbers (87% valid
rationale → 21% correct action) it describes Run 1 almost exactly. The memo's own option
(a) — *re-emit the final artifact as a diff against the model's last stated conclusion* — is
the recommendation that follows from the correct mechanism, and it should be promoted over
the "Wait" probe, not subordinated to it.

## 19. What the grammar/schema tier can and cannot buy

The memo's synthesis table credits "machine-checked schema/grammar" for M1 (sample-text
selectors). **It cannot.** `"pattern": "^BÁO CÁO CHUYÊN ĐỀ"` is schema-valid, grammar-valid,
and semantically catastrophic; no JSON Schema or GBNF grammar distinguishes it from
`"^References"`. The same holds for M4: a fabricated "declared" property is a well-formed
string. Constrained decoding buys **M3** (`\d` in a Lua field) and **D3** (illegal key) — a
real but narrow win over the free integrity-check version of the same rejection, and it
raises the floor for *any* future model rather than catching the error after the fact.

The two most damaging defects across both runs (M1: the map does not bridge content to
template; M4: fabricated measurements) are **semantic**, and only two things catch them: the
selector dry-run (§15.3) and provenance grounding (§15 new). Prioritise accordingly — the
memo's ordering, which leads with grammar-constrained decoding as the "stronger" fix, inverts
the value ranking for our defect distribution.

## 20. The deployment constraint the memo does not model

Every "adoptable solution" in the memo assumes one of two things: **you own the inference
stack** (grammar-constrained decoding, logit masking) or **you can rewrite the pipeline as a
framework program** (DSPy, Guardrails, Instructor). Neither holds here. What we ship is
`SKILL.md` — a markdown file executed by an arbitrary agent inside OpenCode, against an
arbitrary model, where the map is written by a `Write` tool call in a multi-turn loop, not by
a single constrained generation. Constraining that call would require the *harness* to route
tool-call arguments through a grammar endpoint; a markdown file cannot request it.

This gives a clean deployability rule, and it is corroborated by our own compliance data:

> **Anything expressible as a command block the agent must paste, whose output it must
> report, is deployable today and had near-100% compliance in both runs. Anything requiring
> decoding control or a framework rewrite is out of scope for the artifact we ship.**

Both models executed every pasted block faithfully (the only miss was MiMo improvising after
a block failed *silently* — an argument for making blocks fail loudly, not for abandoning the
mechanism). That is the enforcement channel we actually control, and it is the one the memo
does not discuss.

## 21. New check: mechanical sample-text-selector detection

Neither the memo nor Part III proposed this, and it deterministically catches M1 — the worst
defect observed — with no model cooperation and no infrastructure:

> Extract the template's own body text once. For every role whose selector uses `pattern`,
> strip the Lua anchors/classes and test whether the remaining literal appears **verbatim in
> the template's text**. If it does, the selector is matching the template's sample content
> rather than a structural shape → `MAP REJECT`.

Applied to Run 2, all four bad selectors (`^BÁO CÁO CHUYÊN ĐỀ`, `^NGHIÊN CỨU VÀ ĐÁNH GIÁ`,
`^DANH MỤC CÁC`, `^Nội dung`) flag immediately. Selectors keyed on `section` are exempt —
a section *name* legitimately recurs in real content, which is why MiMo's one defensible role
(`reference`, `section: ^TÀI LIỆU THAM KHẢO`) must not flag. Roughly ten lines inside the
integrity check that already exists. This is the cheapest high-value item on the combined
list.

## 22. Salvaging the DSPy insight without DSPy

The memo's most useful *idea* — backtrack to the failing **upstream module**, not the last
output — survives its API's deprecation and needs no framework. M7 happened because the
integrity check said `style 'heading 1' is declared but no role reaches it — gate 9 will
reject the build`, and MiMo read that as "delete the style." Make the reject message name the
step to return to:

> `→ return to step 4/5 and decide whether your ROLE list is wrong. Deleting the style is
> correct ONLY if it is a pandoc-native style the build already reaches.`

One line, no infrastructure, and it closes the exact evasion observed. Same treatment for
every other reject branch.

## 23. Applicability verdict

| Memo recommendation | Applies here? | Action |
|---|---|---|
| Extended schema/semantic validation (illegal keys, self-ref `basedOn`, regex-in-Lua) | **Yes — already ours** | Corroborates §15.2; implement in the existing integrity block |
| Selector dry-run / reask-style feedback | **Yes — highest value** | §15.3 confirmed as the only check that reaches M1-class defects |
| Provenance/grounding layer | **Yes, in weak form** | Cannot hash tool calls from markdown; instead force the contract's *declared* column to be a **verbatim excerpt** of `officecli get` output. Makes M4/M5 visible on inspection |
| Failure messages naming the upstream step | **Yes — free** | §22; the surviving half of the DSPy argument |
| Pre-flight capability canary (AgentIF-backed) | **Yes — cheapest** | §15.7 confirmed, now with a real benchmark behind it |
| Round cap + idempotency on repair loops | **Yes** | Guards against moving Qwen's `required` oscillation inside a retry loop |
| "Wait" probe before finalization | **No — wrong mechanism** | §18; targets detection, our failure was action. Use forced re-emission/diff instead |
| Grammar-constrained decoding (GBNF/xgrammar) | **Not from a SKILL.md** | Needs harness control of tool-call decoding. Buys only M3+D3, which the free checks already catch. Revisit only if the deliverable becomes a hosted pipeline rather than a portable skill |
| DSPy Assertions | **No — API removed** | §17; and `Refine`/`BestOfN` lack the module-targeted backtracking that was the reason to adopt it |

**Net:** the memo is a genuinely useful mechanism dictionary — it names our failures
correctly (knowing-doing gap, missing validation tiers, missing provenance layer, enum
under-specification, instruction-following floor) and confirms Part III's central claim that
enforcement beats prose. Its weakness is that it was written without a model of *what we
ship*: it ranks stack-level interventions above file-level ones, and its two flagship
recommendations are respectively mis-targeted ("Wait") and retracted (DSPy Assertions).
Adopt roughly six of nine items — all of them things that fit inside the Python block the
skill already contains.
