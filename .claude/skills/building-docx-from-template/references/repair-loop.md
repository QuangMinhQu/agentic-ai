# Mandatory fidelity repair loop

## When it runs

After every structural build, compare each created role against its profile exemplar. If formatting
or visual output differs and the profile marks the role `REPAIRABLE`, enter `REPAIRING`; do not
return `REJECT` merely because the first output is visually wrong.

The loop is mandatory for mismatches inside an approved managed zone or strict slot. It does not
authorize changes to preserved surfaces, global shared styles, or undefined source content.

## Delta ledger

Create `fidelity-delta.md` before the first repair and update it after every iteration.

| Role/target | Template exemplar and typed baseline | Output readback/visual observation | Delta/reason | Scoped repair | Iteration | Result |
|---|---|---|---|---|---:|---|

Compare the relevant properties, not a style name: font slots, size, color, weight, emphasis,
alignment, spacing, line rule, indents, keep/widow settings, numbering/list geometry, and table
or cell dimensions/formatting. Cite visual evidence for wrapping, clipping, hierarchy, spacing,
and pagination.

## Repair cycle

1. Re-query the output target IDs and prove every target is inside the authorized zone.
2. Compare target readback and rendered specimen to the recorded template exemplar.
3. Classify the root cause: wrong imported role, missing typed property, unsafe shared-style
   inheritance, list/table geometry, placement/pagination, or render/environment problem.
4. Amend `build-plan.md` with one bounded hypothesis and expected post-readback. Never issue an
   unplanned bulk formatting command.
5. Apply the measured typed recipe only to the identified output targets, then save and re-query.
6. Re-run structural policy conformance, affected semantic/formatting checks, and visual review.
7. Keep the change only if it reduces the recorded delta without regressing a preserved invariant;
   otherwise discard the output copy or roll back the atomic batch and record the result.

Use up to three evidence-based iterations per role/issue class by default. A policy may set a
smaller or larger explicit limit. Repeating the same unsuccessful command is not another
iteration.

## Termination

Delivery may be `REJECT` only after the ledger proves one of these:

- no policy-authorized target scope exists;
- no measured OfficeCLI write/readback recipe exists;
- every bounded repair candidate regresses a protected invariant;
- the allowed, distinct repair iterations are exhausted without an accepted delta.

First attempt `officecli view <output.docx> screenshot --grid auto --out <path> --json`; an
unknown generic `render` command is not a visual-backend check. If the screenshot operation itself
is unavailable, mark the run `BLOCKED — VISUAL BACKEND` and preserve the output plus ledger for a
permitted visual-review environment. Continue typed/readback repairs that do not need pixels, but
never claim visual PASS or `UNSUPPORTED` solely because a sandbox lacks a browser.

## Example: a mismatched H2

If imported Markdown H2 is black, 14pt, or the wrong font while the template H2 is blue, 13pt,
bold, and has measured spacing, select only imported H2 paragraph IDs in the managed zone. Apply
the measured typed H2 recipe, read those IDs back, and inspect their specimen render. Do not alter
the shared `Normal` style or a template-wide heading style if it could affect cover or preserved
TOC material.
