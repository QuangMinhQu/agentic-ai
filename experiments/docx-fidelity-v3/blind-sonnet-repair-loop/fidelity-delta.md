# Fidelity delta ledger

Output/rehearsal: `work/build.docx` → delivered as `output/document.docx`
Template profile: `template-profile.md`
Last updated: 2026-08-19

## Repair state

ACCEPTED

Both deltas below were found during independent post-build readback/visual QA (Gates 6–7), are
inside the approved `whole-manuscript` managed zone, have a qualified target scope and a measured
OfficeCLI recipe per `template-policy.md`'s Fidelity repair authority (max 3 distinct iterations
per role/issue class), and were resolved in 1 iteration each.

| Role/target | Template exemplar and typed baseline | Output readback/visual observation | Delta/root cause | Scoped repair hypothesis | Iteration | Result |
|---|---|---|---|---|---:|---|
| §3.3 inline-code run (`class_weight = "balanced"`) | No template exemplar exists for inline code (see `content-plan.md` Approved transformations); the intended recipe was a Consolas monospace run | Readback showed `font.ascii: None` / `font.latin` absent — the run rendered in the default Times New Roman, indistinguishable from body text | Wrong root cause: the build script's initial recipe used prop keys `font.ascii`/`font.hAnsi`, which are not valid OfficeCLI `run` properties (confirmed via `officecli help docx run`: the correct key is `font.latin`, which sets both the ascii and hAnsi slots together). The keys were silently ignored rather than erroring. | `officecli set output.docx "/body/p[@paraId=7FA37606]/r[2]" --prop font.latin=Consolas` | 1 | Kept — readback confirmed `font.latin: Consolas`, `effective.font.ascii: Consolas`; visually confirmed distinct monospace run on rendered page 3 (`render/build-page3.png`) |
| Title, author, affiliation, H1 (both sub-roles), body, abstract-italic, keywords, bullet-list paragraphs (114 paragraphs total) | Every one of these exemplars carries `lineSpacing: "1.3pt"`, `lineRule: "atLeast"` at the paragraph level (confirmed in the original per-exemplar readback captured while writing `template-profile.md`) | Query showed 114 inserted paragraphs with style `Normal`/`Heading1`/`ListParagraph` and **no** `lineSpacing` key at all; rendered `render/build-page1.png` showed visibly looser vertical rhythm between the title-block author/affiliation pairs than the template's own tightly-packed convention (`render/template-page1.png`) | Missing typed property: the condensed role-recipe dictionaries in `template-profile.md`'s Role exemplars table and in the build script omitted `lineSpacing`/`lineRule` when they were copied down from the full per-exemplar readback — an editing oversight, not a missing capability. H2/H3 and the reference-entry recipe were unaffected (H2/H3 rely on style-level spacing with no paragraph override in the exemplar either; references already had their own correct `1.3x`/`auto` value in the build). | Queried every `whole-manuscript` paragraph with style in `{Normal, Heading1, ListParagraph}` and no existing `lineSpacing`, then applied `officecli set <path> --prop lineSpacing=1.3pt --prop lineRule=atLeast` to exactly those 114 paths in one batch. Table-cell paragraphs and the 5 reference/13 H2/2 H3 paragraphs were excluded by construction (query filter), so no preserved or already-correct property was touched. | 1 | Kept — batch reported 114/114 succeeded; `validate` still passed; `/section[1]` geometry, header/footer refs, and field/bookmark counts re-checked unchanged (no preserved-surface regression); re-rendered `render/build-page1-fixed.png` visually matches the template's tight title-block/body rhythm |

## Iteration evidence

| Iteration | OfficeCLI operation | Target-scope proof | Before/after readback | Structural recheck | Visual specimen | Kept or rolled back |
|---:|---|---|---|---|---|---|
| 1 (inline-code font) | `set /body/p[@paraId=7FA37606]/r[2] --prop font.latin=Consolas` | Single run inside a body paragraph created by this build, inside `whole-manuscript` | Before: `font.ascii` absent (wrong key never took). After: `font.latin: Consolas`, `effective.font.ascii: Consolas` | `validate` passed; no other run/paragraph touched | `render/build-page3.png` — the `class_weight =` span is visually distinct monospace within the surrounding Times New Roman sentence | Kept |
| 1 (lineSpacing, 114 paragraphs) | `batch` of 114 `set … --prop lineSpacing=1.3pt --prop lineRule=atLeast` | All 114 paths independently re-queried immediately beforehand (style ∈ {Normal, Heading1, ListParagraph} AND lineSpacing absent), all inside `whole-manuscript` | Before: `lineSpacing` key absent on all 114. After: `lineSpacing: "1.3pt"`, `lineRule: "atLeast"` on all 114 (spot-checked on the title and one author paragraph) | `validate` passed; `/section[1]` format dict byte-identical before/after; `field` count still 1; `bookmarkStart` raw count still 0; `stats` paragraph/table/style counts unchanged (formatting-only change) | `render/build-page1-fixed.png` vs `render/template-page1.png` — title-block density now matches; full document re-rendered as `render/build-contact-v2.png`, still exactly 6 pages, last page (`render/build-v2-page6.png`) still the appendix table with no trailing blank page (`render/build-v2-page7.png` confirmed blank/beyond-content) | Kept |

## Termination evidence

Not applicable — no role reached `REJECT`. Both identified deltas were resolved within 1 iteration
each (well inside the 3-iteration cap), and post-repair readback/visual review found no further
deltas on any role in the Role fidelity table of `template-profile.md`.
