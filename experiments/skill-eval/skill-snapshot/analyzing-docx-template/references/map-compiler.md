# The map compiler — step 6, one block

Compile → stamp → dry-run → validate, as a **single program**. It was two blocks once (a
compiler, then an integrity check) and that is precisely why the compiler became optional:
you can run the second without the first, and both cold-start models did exactly that,
hand-writing a map and then validating it. Both maps passed. There is now no way to obtain a
map the build will accept except by running this.

You author **one file** before this block: `pick.json`. Everything else is computed.

## What the stamp buys

The compiler writes a `compiled` object into the map:

```json
"compiled": {
  "tool": "map-compiler v3",
  "at": "2026-08-10",
  "tool_sha":   "<sha256 of compile_map.py itself>",
  "inputs_sha": "<sha256 of pick.json + clusters.tsv>",
  "body_sha":   "<sha256 of the map minus this object>",
  "geom": ["size", "align", "indent", "spaceBefore", "spaceAfter",
           "hangingIndent", "firstLineIndent", "rightIndent"],
  "bool": ["bold", "italic"]
}
```

Four consequences, and none of them requires a rule that names a property:

* **A hand-written map has no stamp** → rejected before anything else is checked.
* **A map edited after compilation has a stale `body_sha`** → rejected. Editing the generated
  map is the failure mode this replaces, not a workflow anyone should have.
* **A map stamped by a transcribed compiler has the wrong `tool_sha`** → rejected. A
  paraphrase loses checks silently and always in the direction of fewer.
* **The legal key vocabulary travels inside the artifact.** This validator, and gate 10 in
  the build, read `compiled.geom`/`compiled.bool` rather than each holding a copy. Widen the
  compiler and every downstream check widens with it — no check ever names a property, so no
  check is shaped around the property that happened to break once.

## The block

```bash
: "${TPL:?set TPL in step 1 and run the steps in one shell}"
EV="${TPL%.docx}.evidence"
MAP="${TPL%.docx}.map.json"; CAND="$EV/map.candidate.json"
CC="${CC:-.opencode/skills/analyzing-docx-template/scripts/compile_map.py}"
[ -f "$CC" ] || CC=$(find . ~/.config/opencode -name compile_map.py 2>/dev/null | head -1)
FILTER="${FILTER:-.opencode/skills/building-docx-from-template/scripts/apply_roles.lua}"
[ -f "$FILTER" ] || FILTER=$(find . ~/.config/opencode -name apply_roles.lua 2>/dev/null | head -1)
[ -f "$CC" ] && [ -f "$FILTER" ] || { echo "compile_map.py / apply_roles.lua not found -- set CC= and FILTER="; exit 1; }
CONTENT="${CONTENT:-}"                  # a real content .md, if the task supplied one

python3 "$CC" "$TPL" "$EV" "$CAND" "$FILTER" "$CONTENT" && mv "$CAND" "$MAP" && echo "map -> $MAP"
```

The compiler is a **script, not a block to transcribe**, and its stamp carries its own
sha256. Measured 2026-08-10: a model retyped the pasted version and silently dropped four
checks — every WARN among them — then reported `MAP OK` on a map that wrapped all nine
content headings in a body style. Invariants §4 already said *paste the block whole*; §11
says an advisory sentence does not land. Gate 10 now compares `compiled.tool_sha` against
the installed script, so a paraphrased compiler produces a map the build refuses.

Read `compile_map.py` if you need to know what a rejection means; do not reimplement it.

## What it checks

Everything it rejects is a predicate over the **claim record** — which block index, of which
type, each role actually claimed, in the template round-trip and in real content. A count
cannot separate *matched what it was written for* from *swallowed the document*; the record
can, and a check added later reads data that is already there.

| rejection | what it measures |
|---|---|
| claimed a `Header`/`Table` its `match.block` did not name | wrapping one in a `custom-style` Div replaces what its type meant: the heading leaves the outline and the TOC |
| `block: "*"` claiming a mixture of types | a role that styles two kinds of block is two roles |
| pattern using `%a %u %l %w` on a corpus with non-ASCII text | Lua letter classes are BYTE classes — `^DANH M%a+` matches `DANH MUC` and never `DANH MỤC`, covering part of the corpus and dropping the rest in silence |
| a role dead in the map but alive on its own | the filter never re-wraps a claimed block, so an earlier role starved it. Shadowed, not dead |
| more than one selector-less role, or one that is not last | it takes every block the roles below it were written for |
| a pattern that excludes almost nothing of what its `match.block` already selects | a fallback wearing a selector |
| template answers it, real content never | sample-text-bound — see the column table below |

That last one used to ask whether the pattern *looked* structural — whether it contained a
`%`. Measured 2026-08-10: a model that wanted the gate to pass rewrote `^DANH MỤC` as
`^DANH M%a+` in one edit, said so out loud, and passed. A syntactic proxy for a semantic
property is gameable by construction; the two-corpus contrast is not, because only what the
selector *claims* can change it.


`MAP REJECT` leaves the candidate in `$EV/` and writes no map: the build cannot pick up a
rejected file. Fix `pick.json` — never the candidate — and re-run the block.

## Reading the two dry-run columns

The block prints, per role, how many blocks the selector claims in the **template's own
round-trip** and in the **content** (`n/a` when the task supplied none). The signature table
is measured, not reasoned:

| template | content | meaning |
|---|---|---|
| >0 | 0 | **sample-text-bound** — the selector was copied out of the template. `MAP REJECT` |
| >0 | >0 | structural landmark. Fine |
| 0 | >0 | structural, answered only by real content. Fine |
| 0 | 0 or n/a | **WARN — unverifiable.** A dead selector and a legitimate shape selector are provably indistinguishable here |

Two things this table settles that a single column cannot. A template-side dry-run **does
not** expose a sample-text selector — those selectors match the template by construction
(measured: the four bad roles of run 2 scored 1, 1, 2, 1, never 0). And the 0/0 quadrant has
no analysis-time answer at all, which is why it is a WARN that the contract must carry rather
than a verdict. Caption roles live there permanently: Word caption numbers are `SEQ` fields
and round-trip to `..`, so `%d` never matches a template's own captions.

## `pick.json`

The one hand-authored file in the pipeline. A bare list of roles, or an object with `roles`,
`skipped` and `note`:

```json
{
  "roles": [
    { "cluster": 5, "id": "title", "style": "Tpl Cover Title", "as": "para",
      "match": { "block": "Header", "level": 1, "index": 1 },
      "why": "cluster #5, 2 paragraphs, 15pt bold centred -- the cover title, which sits on Normal" }
  ],
  "skipped": [
    { "cluster": 13, "why": "page-number label Word emits into the TOC, not typography" }
  ],
  "note": "the look lives in direct formatting on the cover; named styles are truthful"
}
```

`cluster` is the `#N` printed by step 4; omit it for a role whose style needs no measured
geometry. `match` semantics: `role-map.md`. `why` must quote the measured cluster or section
— it is checked by a reader, and a `why` that speculates about the content file is how run 1
shipped a rationale its own author had rejected four times.
