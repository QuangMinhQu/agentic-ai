# DOCX strict-fidelity V2 specification

Version: 2.1.0

## Modes

`strict-fidelity` preserves the template package and requires every content block to be
explicitly bound to a measured recipe. A missing role, unverified binding, implicit style
fallback, critical formatting mismatch, unsupported visual property, partial OfficeCLI batch,
or unreviewed visual output prevents delivery.

`normalized-styles` may normalize direct formatting into named styles and may use declared
fallbacks. It is useful for editable drafts, but its output must never be reported as a strict
fidelity pass.

## Status machine

- `PASS`: every machine gate passes and visual review is accepted.
- `REJECT`: the input is in the supported scope, but a required assertion failed.
- `UNSUPPORTED`: the template or content requires a capability outside the declared support
  boundary.
- `LIMITED`: machine assertions pass, but the renderer or an optional property cannot be
  established strongly enough for `PASS`.

Status precedence is `REJECT` > `UNSUPPORTED` > `LIMITED` > `PASS`. `UNREVIEWED` is a visual
state, never a synonym for `PASS`.

## Binding review

A binding is verified because a reviewer decided about that block, never in bulk. Strict
delivery accepts only bindings whose `verification` is `reviewed`, which requires a
`binding-review-v1` artifact carrying, per block, a decision and a written basis. A blanket
confirmation is still possible but is recorded as `blanket-confirmed` and refused by strict
compilation; it survives only on the explicitly experimental `--allow-unqualified` path, whose
verdict is capped below `PASS` anyway.

## Delivery-critical assertions

For each generated paragraph or run, strict mode compares:

- base paragraph style ID/name;
- ASCII, High ANSI, East Asia, and complex-script font slots;
- size, bold, italic, underline, strike, caps, and small caps;
- text color and paragraph shading when measured;
- alignment, space before/after, line spacing/rule;
- left, right, first-line, and hanging indents;
- keep-next, keep-lines, page-break-before, numbering level, and outline level;
- table recipe and cell text for generated tables;
- semantic block identity, recipe provenance, and section slot.

Run-level direct formatting is compared per character, so a writer that merges or splits runs
is not penalised while one that drops a property across part of a line is.

Font family or size mismatch is always `REJECT`. A missing required effective property is
`REJECT`. A property that affects appearance but cannot be written/read back is
`UNSUPPORTED` before build in strict mode.

Strict mode copies typography; it never invents it. Content whose block kind the template has
no exemplar for is `UNSUPPORTED` before build, including an equation delivered into a template
that contains no equation of its own: there is nothing to measure, so the writer default would
be a guess.

## Tolerances

- lengths represented in points: absolute error at most 0.10 pt (2 twips);
- integer OOXML values: exact unless the capability matrix declares a unit conversion;
- RGB colors: exact after `#RRGGBB` normalization; theme colors must retain the measured
  theme token rather than being approximated by RGB;
- boolean, enum, style, numbering, and outline values: exact;
- renderer pixels: no automatic tolerance produces `PASS`. A contact sheet must be reviewed.

## Initial support boundary

Supported in strict mode:

- one unambiguous body flow and one final body-level section definition;
- paragraphs, headings, flat/nested lists, and rectangular tables; display and inline
  equations only into a template that carries an equation of its own;
- measured paragraph/run formatting expressible by a capability classified as
  `typed-roundtrip` or by a tested, recorded raw fallback;
- template styles, theme, numbering, headers, footers, relationships, and section geometry
  preserved by copying the original package before OfficeCLI operations.

Hard-refused as `UNSUPPORTED` until an insertion model is present:

- cover/front matter that must remain while generated content starts at a later anchor;
- multiple content sections or content controls requiring distinct placement;
- form/signature blocks or floating objects that must be filled in place;
- merged/irregular Markdown tables, unsupported inline raw content, or a critical property
  classified as lossy/unsupported by the runtime probe.

## Preserved field regions and recorded raw fallbacks

A Word field that spans more than one body element -- a table of contents and its cached
entries -- has no typed writer, because the cached result cannot be recomputed without Word.
Such a region is replayed verbatim as one raw OOXML operation carrying the source ordinal range
and the digest of the XML it came from. A build that regenerates a table of contents instead
must set `updateFields` and report the field result as `LIMITED`, never as computed.

Every recorded raw fallback needs its own readback test. The verifier reads the written XML
back and compares it, prefix-independently, against the recorded source; a raw operation with
no readback test is a silent edit and is not allowed.

## Qualification comparison scope

Self-reconstruction compares the delivery-critical properties listed above, plus text, element
counts, field instructions, bookmark names and section geometry. It deliberately does not
compare Word revision identifiers, proofing language, paragraph-mark run properties, OfficeCLI
provenance keys, a picture's Word object name, a border's `space` component, or a paragraph's
trailing space: none of them changes what a reader sees, and no OfficeCLI writer path exists
for several of them, so comparing them would be a gate no writer could pass.

The scope is declared inside `template.qualification.json` rather than left implicit, and every
difference that falls outside it is still counted and sampled in `nonCriticalDivergences`, so a
reader can see exactly what was not compared and how far it diverged.

Because the writer emits point bookmarks, where a bookmark closes is not compared; the set of
bookmark start names is compared in full, and preserved `PAGEREF` fields resolve to the start.

## Artifact and replay contract

A build is reproducible from `template.docx`, `content.md`,
`template.profile.v2.json`, and `content.binding.json`. A self-reconstruction stays inside the
same four inputs: its ordered body sequence, its per-block measured formatting and its measured
inline content all live in the binding artifact. The compiler emits the complete
`officecli-plan.json`; the executor performs one atomic OfficeCLI batch after copying the
template. No post-build edit is allowed. The verifier independently reads the result and
writes `fidelity-report.json`.

Every content block must be in exactly one state: verified binding, explicitly ignored with a
reason, or unsupported with a reason. Strict compilation accepts only verified bindings and
allowed ignores (for example, a Markdown horizontal rule explicitly declared non-rendering).

## Acceptance examples

- A body exemplar measures 13 pt Times New Roman in all four font slots; readback is identical,
  the binding is verified, and visual review is accepted: eligible for `PASS`.
- A heading uses the correct text appearance but loses `outlineLvl`: `REJECT`.
- A reference paragraph receives the caption recipe: `REJECT` even when the claim count is
  unchanged.
- A 13 pt exemplar reads back as 12 pt: `REJECT`.
- A contact sheet exists but nobody/vision has reviewed it: visual `UNREVIEWED`, final
  `LIMITED`.
- A two-section cover template has no insertion anchor: `UNSUPPORTED` before writing output.
