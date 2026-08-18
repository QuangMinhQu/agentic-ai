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
  "geom": ["lineRule", "align", "size", "lineSpacing", "spaceBefore", "…"],
  "bool": ["bold", "caps", "italic", "…"],
  "cluster_alias": {"smallcaps": "smallCaps", "…": "…"},
  "waived": {"font.cs": "invariants 2 -- a role style never names a typeface"}
}
```

### `blockStyles` — pointing a block KIND at a style the template already has

```json
"blockStyles": { "Header3": "heading 3", "CodeBlock": "Source Code", "ListItem": "List Paragraph" }
```

The build gives every block kind a style from the first tier that answers: this map's
`blockStyles`, then `references/default-style-map.json` (names common enough to guess), then a
`WARN` naming the kind and every name it tried, falling back to the body style. That WARN is
the signal to add an entry here — it appears in the **build log**, not on the gate sheet:

```
WARN unrecognised block kind Header3 (2 block(s)): no style in `blockStyles`, and none of
['Heading3', 'heading 3'] is defined by this template ... Declare one in the map's
`blockStyles` to fix it.
```

It **reaches** an existing style and cannot create one — if the template has nothing suitable,
that block kind needs a role instead. Either the `w:name` or the `styleId` may be written; the
compiler resolves to whichever form the build wants. A name the template defines under neither
is a `PICK REJECT`.

*Measured 2026-08-17: this key had been readable by the build and documented in the build
skill since before the compiler existed, and `compile_map.py` had never heard of it — so a
`pick.json` carrying one was silently dropped, and `body_sha` made hand-adding it impossible.
The fix every WARN recommended pointed at a door that was not there.*

### `restyle[]` — repairing a template style whose own definition is fiction

A role creates a **new** style. It cannot reach one the template already defines — and when
that definition is a lie, the output uses the lie while the template renders the truth.

```json
"restyle": [
  { "style": "heading 1",
    "why": "declares 18pt while 9 of its own 11 paragraphs set 13pt bold; the 18pt is a leftover the template's author overrode everywhere" }
]
```

No selector, nothing matched, nothing claimed — the build already puts markdown `#` on
`heading 1` through its default style map, and this repairs that style **in the output's
copy** to whatever the template's own paragraphs measure. `<evidence>/style-overrides.json`
holds the measurement (majority value per property, per style), because `cluster.py` cannot:
it groups only paragraphs on `Normal`, which is every paragraph except the headings.

The compiler will reject an entry that names a style the template does not define, has no
`why`, or would change nothing. It copies **only** values the style does not already produce,
so a restyle can move the output toward the template and never away from it.

Two different defects qualify, and the second is easy to miss:

| | example |
|---|---|
| **contradiction** — declares X, its paragraphs say Y | `heading 1` declares `18pt`, 9/11 paragraphs set `13pt` |
| **omission** — declares nothing, its paragraphs all set it | `heading 2` declares no weight, 14/14 paragraphs are bold |

Step 2's `contradicted` list only knows the first kind. Both produce the same flattened
document, so both belong here. **The `shared style drift` WARN on the gate sheet names every
style that needs one** — it compares what the template renders against what the output
renders, and goes quiet when the repair lands.

`geom`/`bool` are **not a fixed list**. The compiler probes officecli — a scratch document, a
scratch style, one `set` per distinct property the picked clusters carry, at the value the
template measured — and keeps whatever sticks. So the vocabulary is exactly what this
officecli will write, it differs from map to map, and `waived` records why anything measured
did not make it (a font, per invariants 2, or officecli's own refusal quoted verbatim).

Asking officecli rather than reading `officecli help docx style` is deliberate: measured
2026-08-16, that help omits `hangingIndent`, which works, and it documents nothing for
`indent`, which is refused outright and has to be spelled `leftIndent`.

Four consequences, and none of them requires a rule that names a property:

* **A hand-written map has no stamp** → rejected before anything else is checked.
* **A map edited after compilation has a stale `body_sha`** → rejected. Editing the generated
  map is the failure mode this replaces, not a workflow anyone should have.
* **A map stamped by a transcribed compiler has the wrong `tool_sha`** → rejected. A
  paraphrase loses checks silently and always in the direction of fewer.
* **The legal key vocabulary travels inside the artifact.** This validator, and the build's
  `role styles match the map` gate, read `compiled.geom`/`compiled.bool` rather than each
  holding a copy. Widen the
  compiler and every downstream check widens with it — no check ever names a property, so no
  check is shaped around the property that happened to break once.

## The block

```bash
python3 .claude/skills/analyzing-docx-template/scripts/compile_map.py --tpl <template.docx> [--content <content.md>]
```

The evidence dir, the candidate path, the map path and `build_docx.py` are all derived from
`--tpl`; the candidate is promoted to `<template>.map.json` only after it validates. The
dry-run runs **THE BUILD ITSELF** in `--roles-only` mode — not a copy of its matcher, because
the copy is exactly what went wrong (see the note below).

*Until 2026-08-13 this was a shell block opening with `: "${TPL:?set TPL in step 1 and run the
steps in one shell}"`. opencode gives every bash call a fresh shell, so that requirement could
not be met: measured that day, `$TPL` was empty from the second call onward and the run never
reached this script at all. The positional form
`compile_map.py TPL EVIDENCE CANDIDATE BUILD_DOCX_PY [CONTENT]` still works for anyone holding
all five paths.*

The compiler is a **script, not a block to transcribe**, and its stamp carries its own
sha256. Measured 2026-08-10: a model retyped the pasted version and silently dropped four
checks — every WARN among them — then reported `MAP OK` on a map that wrapped all nine
content headings in a body style. Invariants §4 already said *paste the block whole*; §11
says an advisory sentence does not land. Gate 10 now compares `compiled.tool_sha` against
the installed script, so a paraphrased compiler produces a map the build refuses.

Read `compile_map.py` if you need to know what a rejection means; do not reimplement it.

### How to read it

`main()` is eight lines — the phases, in the order they happen:

```
load_inputs → probe_writer_vocabulary → compile_styles_and_roles → apply_restyle
            → assemble_body → run_dry_runs → validate → report
```

Each phase opens by reading what it needs off `ctx` and closes by writing what it produced, so
a phase's whole interface is its first and last lines. Start from the phase whose name matches
the message you are chasing; a `PICK REJECT` about `pick.json` is in `load_inputs`, one about a
selector is in `validate`.

*Restructured 2026-08-17, and it was a flat 1119-line script until then: 63 module-level names
crossed what are now phase boundaries, and nothing said which part produced a name or which
later part depended on it. The change is behaviour-neutral by measurement, not by argument —
all three fixture maps recompiled to a byte-identical body, and all 20 injected defects came
back with the same verdict and the same rejection wording. Only `tool_sha` moved, which is why
`recompile_maps.py` exists.*

`Ctx` uses `__slots__` deliberately: a typo in `ctx.styels` is an AttributeError, where a plain
object would accept the write and leave the real field untouched — the silent-wrong-answer
shape this pipeline keeps being bitten by.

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


`MAP REJECT` leaves the candidate in `<template>.evidence/` and writes no map: the build
cannot pick up a rejected file. Fix `pick.json` — never the candidate — and re-run the
command.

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
