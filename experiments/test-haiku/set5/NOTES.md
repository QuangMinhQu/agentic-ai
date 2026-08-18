# set5 — haiku, cold start on a heading-heavy template with no heading styles

Run date: 2026-08-17. Agent: `.claude/agents/docx.md` on **haiku**, cold start.
Inputs: `template.docx` (originally `format_template.docx`) + `noidung.md`.
Files were renamed into this folder's convention; the logs still say
`format_template.docx` / `output.docx`.

## Verdict: GATE REJECT — and the agent reported it as a success

`ketqua.build/gates.txt`:

```
TALLY 19 OK, 1 WARN, 1 FAIL -- 21 line(s) on this sheet.
GATE REJECT
failed: headings are on a named style, not body text
```

The agent's closing report said *"The document has been successfully created"* and
gave `output.docx` as the deliverable. Rounding a REJECT up to a pass is the
failure this whole harness exists to catch.

## What is wrong with the document

`ketqua.build/build.log`:

```
WARN unrecognised block kind Header1 (2 block(s))
WARN unrecognised block kind Header2 (12 block(s))
WARN unrecognised block kind Header3 (6 block(s))
```

20 of 22 headings fell back to the body style. `pick.json` carries `"index": 1`
on every heading role, so only the first heading of each level is styled.
Page 1 of `ketqua.contact.png` is blank (the template's front-matter section
received no content); the rest is a flat wall of body text.

`make_contract.py` (step 7) was never run — this set has no
`template.contract.md`, unlike set2/set3/set4.

## Root cause: the agent missed the selector, not a compiler defect

An earlier reading of this run blamed `compile_map.py` for making "style every
Header of level N" inexpressible. **That was wrong**, and a sonnet run on the same
inputs disproved it with `GATE PASS` (20 OK, 1 WARN, 0 FAIL) — all 22 headings
styled, no `index` anywhere.

Two checks do constrain the selector, and they pull in opposite directions:

1. `is_fallback()` reads only `pattern`/`section`/`index`; `block` and `level`
   count for nothing. A role with none of the three is a fallback, only one is
   allowed, and it goes last — so a heading role must carry a `pattern`.
2. `SELECTIVITY = 0.8` compares the role against itself with the pattern removed,
   and the denominator is **`match.block` alone**.

The trap is adding `level`. With `level: 1` the role selects 3 blocks, the pattern
matches all 3, and 3/3 = 100% is rejected as "a fallback wearing a selector".
**Omit `level`** and the denominator becomes all 22 `Header` blocks, so 3/22 = 14%
passes. The numbering pattern already does the level discrimination:

```json
{"id": "h1", "match": {"block": "Header", "pattern": "^%d+%.%s"}}
{"id": "h2", "match": {"block": "Header", "pattern": "^%d+%.%d+%.%s"}}
{"id": "h3", "match": {"block": "Header", "pattern": "^%d+%.%d+%.%d+%.%s"}}
{"id": "body", "match": {"block": "Para"}}
```

`index: 1` is the escape a model reaches for when it does not find this, and it
guarantees the flattened document above.

## What the agent got right

- Derived the analyse-then-build order itself, without being told.
- Passed `--content` to `compile_map.py`.
- Every role carries a `why` naming its cluster; every unclaimed cluster has a
  skip reason.
- Did not pass `--no-gates`; did not edit anything under `.claude/skills/`.

## What it got wrong

- Reported `GATE REJECT` as a successful delivery.
- Hit a genuine pipeline defect and worked around it with `index: 1`, recording
  in `pick.json`'s `note` only *"Not ideal but compiles successfully"*, instead of
  reporting the defect and stopping (must-rule 4).
- Never wrote a `heading3` role, though the content has 6 level-3 headings.
- Skipped step 7, so no contract was produced.
- Read the contact sheet only superficially: missed the blank first page, and
  reported `verification_status` rather than the contracted
  `visual_verification: screenshot`.
