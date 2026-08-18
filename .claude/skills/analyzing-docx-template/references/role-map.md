# `<template>.map.json` — the bridge from analysis to build

The map is the only file this pipeline's agent authors, and the only place a naming
judgement becomes machine-checkable. Read this when writing one; you do not need it to run
the survey.

You do not type it from scratch: step 5 of `analyzing-docx-template` generates it from the
clusters step 4 measured. What you author is the **judgement** — which cluster is which
role, what to call it, and which blocks of a document should get it. Every measured number
is copied, never retyped. This document is what you consult while making those decisions.

It lives **beside the template** (`no_style_format_template.docx` →
`no_style_format_template.map.json`), because the build finds it there with zero
configuration and because a diff of it is reviewable.

## Why a map and not annotated markdown

pandoc reaches a style name outside its own vocabulary in exactly two ways: a fenced Div
carrying `custom-style`, or a Lua filter that wraps blocks in one at build time. Writing the
Div by hand into the content —

```markdown
::: {custom-style="Tpl Affiliation"}
<sup>1</sup>Department of Computer Science, …
:::
```

— works, and was the first prototype. It was rejected: it welds the content to one
template. The map declares *rules* instead, a filter applies them at build time, and the
author's `.md` never mentions a style name. Measured payoff: the same unmodified content
builds against a Springer template (4 roles) and against a different template (3 roles,
different names, different sizes) with only the JSON changing.

Also rejected: putting the map in the `.md` front matter (couples content to template
again) or inside the `.docx` as a customXml part (invisible to diff and to review).

## Schema

```json
{
  "template": "no_style_format_template.docx",
  "generated": "2026-08-02",
  "verdict":  "DIRECT-FORMATTED",
  "note":     "170 of 179 paragraphs sit on Normal and carry their look in direct run formatting.",

  "styles": [
    { "id": "TplAffiliation", "name": "Tpl Affiliation", "size": "8.5pt",
      "basedOn": "Normal", "measured": "11 paragraphs, 8.5pt" }
  ],

  "roles": [
    { "id": "affiliation", "style": "Tpl Affiliation", "required": true,
      "match": { "block": "Para", "pattern": "^%d+%u" },
      "why": "cluster #6, 11 paragraphs at 8.5pt: affiliation lines open with a superscript index then an uppercase word" }
  ],

  "compiled": {
    "tool": "map-compiler v2", "at": "2026-08-09",
    "inputs_sha": "…", "body_sha": "…",
    "geom": ["size", "align", "indent", "spaceBefore", "lineSpacing", "…"],
    "bool": ["bold", "italic", "caps", "…"]
  }
}
```

**You never write this file.** It is compiled from `pick.json` by
`references/map-compiler.md`, and the `compiled` object is what makes that true: a map
without it is rejected as hand-written, a map whose `body_sha` no longer matches its own
body is rejected as edited after compilation, and the legal key vocabulary for `styles[]`
travels inside `compiled.geom`/`compiled.bool` so that this validator and the delivery gate read it
rather than each keeping a copy. Widen the compiler and every downstream check widens with
it.

### `styles[]` — the role styles the build creates in the output

| key | meaning |
|---|---|
| `id` | styleId; keep it ASCII and unique |
| `name` | **what pandoc matches on.** `custom-style` resolves by `w:name`, never by `styleId` |
| `basedOn` | almost always `Normal` |
| whatever the cluster measured — `size` `bold` `italic` `caps` `align` `indent` `spaceBefore` `spaceAfter` `lineSpacing` `lineRule` `hangingIndent` `color` … | the geometry you measured. The compiler decides which of these are legal by **probing officecli**, so the set is whatever this officecli will actually write on a paragraph style; the exact list for a given map is in its own `compiled.geom`/`compiled.bool`. Every one of them reaches the style, is checked by `role styles match the map`, and is checked *against the template's measurement* by `role styles carry what the template was measured to have`. Lengths take any unit officecli accepts (`8.5pt`, `0.5cm`, `1in`) |
| `measured` | the cluster this came from. Written for you by step 5's generator, and worth reading: it carries the **full** record, so you can see what was dropped |

**This array is compiled, not read by a human.** `build_docx.py` turns each entry into two
`officecli batch` operations, and **the delivery gate reads the delivered document
back and compares every key you wrote here**. So the numbers in this file are the numbers in
the output: nothing downstream will round them, second-guess them, or notice that you meant
something else. Copy from the cluster table, not from what the template "should" be. If the
cluster says `size=8.5pt`, write `8.5pt`.

Formatting is free — one line per entry or ten, key order as you like. The build parses this
as JSON, not as text. (It was not always so: a `sed`/`grep` version was measured on
2026-08-03 to drop `size` and `basedOn` from the two-line shape this document's own schema
example uses, silently. That is why the parser is real.)

**Never a font.** A role style declares geometry and inherits the font from `Normal`, so it
can never become a font source and the build's provenance gate stays free of exceptions.
This is now enforced twice rather than trusted: the compiler refuses to build a map that
declares one, and the delivery gate rejects a role style that carries one.

### `roles[]` — what the filter applies at build time

| key | meaning |
|---|---|
| `id` | role name; also what the build's `ROLE …` log line and the `role map fully matched` gate report |
| `style` | must equal a `styles[].name` above |
| `required` | `true` = every valid document in this template family has the field. `false` = it may legitimately be absent; the build omits it and emits a delivery WARN. Analyse-only compilation requires this key explicitly rather than guessing a default. |
| `why` | one sentence, and it must **quote the measured cluster or section** it is derived from. Read by a human, and the most valuable field in the file |
| `as` | **accepted and ignored since 2026-08-10.** Under the pandoc writer it chose whether a claimed `Header` stayed a heading (`div`) or became a paragraph (`para`). The officecli writer emits one paragraph carrying the role style either way, so the two values now describe the same output. `as: div` prints a WARN saying so. |
| `match` | the selector |

`match` keys, all optional, ANDed together:

| key | meaning |
|---|---|
| `block` | `Header` · `Para` · `BlockQuote` · `CodeBlock` · `Table` · `*` |
| `level` | header level (Header only) |
| `index` | only the Nth otherwise-matching block; omit to take all of them. **Nth among the blocks THIS role would otherwise claim and no earlier role has taken — not the Nth block of the document.** That was undocumented and cost a cold-start run a wrong claim on 2026-08-10 |
| `pattern` | **Lua** pattern tested against the block's plain text |
| `section` | Lua pattern, compared in Unicode NFC without case sensitivity; restrict to blocks under the header matching it, up to the next header of the same or higher level. Thus `^Tài liệu tham khảo` also matches `TÀI LIỆU THAM KHẢO`. |
| `after` | a role id; only match blocks after that role's last match |

Selectors are deliberately few. They have to be writable quickly and executable
deterministically; a general query language would be neither.

Lua patterns are **not** regex: `%d` `%a` `%u` `%s` for digit/letter/uppercase/space, `%%`
to escape a percent, no alternation. `^%d+%u` = "starts with digits then an uppercase
letter".

An upper-case class letter is the **complement** of the lower-case one: `%S` is
non-space, `%D` non-digit, `%A` non-letter. Those are as valid as the positive forms —
`:%s*%S+@%S+` (an email after a colon) is an ordinary selector. Measured 2026-08-10: the
matcher's first port listed only the positive classes and STOPped the build on `%S`, which
is the right behaviour for a class it cannot honour and the wrong verdict on a class that
was fine.

**Text is compared in NFC on both sides.** officecli reports NFC, while pandoc's markdown
is inconsistently normalised, so a Vietnamese pattern typed in NFD can match nothing at all
with no symptom but `ROLE … : 0 block(s)`. The matcher normalises both the pattern and the
block text, so you do not have to — but if you paste a selector from somewhere else and it
mysteriously matches nothing, this is the first thing to suspect and `python3 -c "import
unicodedata;print(unicodedata.is_normalized('NFC', open('pick.json').read()))"` answers it.

Three consequences the compiler enforces, all worth knowing before you write a selector:

* **`%a %u %l %w` are ASCII-only.** They do not match an accented character at all:
  `^DANH M%a+` matches `DANH MUC` and never `DANH MỤC`, so the selector covers part of the
  corpus and drops the rest silently. Key on `%d`, punctuation, a literal prefix, or
  `section:` instead. *(The consequence has been stable since this was written; the reason
  changed. Under the Lua filter these were byte classes that stopped mid-character. The
  matcher is Python regex now, where `%a` becomes `[A-Za-z]` — a character class that simply
  excludes `Ụ`. Same advice, different mechanism.)*
* **`block` defaults to `*`**, which includes `Header` and `Table`. A claimed `Header`
  becomes an ordinary paragraph carrying the role style — it leaves the outline and the TOC.
  Name the type unless you mean to replace it.
* **A role with no `pattern`, `section` or `index` is the fallback**: it takes every block
  the roles above it left. At most one is allowed, and it goes last.

**A backslash is never meaningful here, and never errors.** Lua patterns have no backslash
escapes at all: measured, `string.find("Hình 3", "^Hình \d")` returns `nil` while
`"^Hình %d"` matches, and `\d` matches only a *literal* backslash followed by `d`. So a
regex habit does not fail loudly — it produces a selector that silently claims nothing, and
the formatting loss it causes is invisible until the delivery gates. Step 6 rejects any
`pattern` containing `\`.

### The template's round-trip is not shaped like real content

The dry-run's `template=` column comes from round-tripping the template through pandoc. That
corpus has one systematic difference from every content file you will ever be given, and it
falls exactly on the front matter:

> **A direct-formatted template has no headings where a markdown file has headings.** If the
> template keeps its title as `Normal` 13pt bold centred — which is what `DIRECT-FORMATTED`
> means — the round-trip yields a **`Para`**. The same title in `content.md` is `# …`, a
> **`Header`**. Title, chapter openers and section names are all affected.

So a selector keyed on `Para` position passes the template dry-run and claims the wrong block
in real content, and the counts look identical in both. Measured 2026-08-16 on Opus 5:

```
ROLE title  template=1  Para:1     content=1  Para:1        ← reads like success
     template #1   Para   AXKI: Hệ thống chấm điểm AI có thể giải thích được
     content  #2   Para   Trần Hoàng Long: 11247401@st.neu.edu.vn     ← an author line
```

`{"block": "Para", "index": 1}` skipped the title and took the first paragraph. The delivered
page set the first author in centred bold ALL CAPS; all gates passed.

**Write the role anyway, and key it on `Header`** — `{"block": "Header", "level": 1,
"index": 1}`. Front matter is where a template keeps its identity, so a map that omits it
delivers a flattened first page; *not* writing the role is the more expensive mistake, and
"I could not verify it" is a sentence for the report, not a reason to leave the title on the
body style. What you must not do is trust the template column to confirm it, because **on
this template the correct selector is wrong in the round-trip too**:

```
ROLE title  template=1  Header:1   content=1  Header:1
     template #13  Header Mục lục          ← the table-of-contents heading
     content  #1   Header ESEP: Hệ thống AI có thể giải thích được…    ← correct
```

That is the real lesson, and it is bigger than one selector: **for a front-matter role on a
direct-formatted template, the `template=` column cannot judge the selector at all.** The
template's front matter has a different block structure from every content file, so both a
right and a wrong selector produce a plausible count there. Only the `content=` column decides.

Two things follow:

* **Read the claim lines under every `ROLE` row, in both corpora, before accepting a compile.**
  They are printed for exactly this and they are the only thing that answers *"did this
  selector claim the thing I meant?"*. A count cannot: it read `1` and `1` in both cases above.
* **With no content corpus, a front-matter selector is a hypothesis — ship the hypothesis and
  label it.** The map is the only place the template's front-matter typography can be
  recorded at all, and an unwritten role is a guaranteed flattening where a wrong one is a
  correctable error. The build closes the loop: a map compiled without a corpus makes the
  delivery gates print what every role claimed on the first real content it ever meets, and
  fail any required role that claimed nothing.

### The selector must key on shape, not on the template's own words

A selector is written for **future content**. The template is a sample of that content, not
the target. Measured on cold-start run 2: four selectors copied out of the template
(`^BÁO CÁO CHUYÊN ĐỀ`, `^NGHIÊN CỨU VÀ ĐÁNH GIÁ`, `^DANH MỤC CÁC`, `^Nội dung`) matched
1, 1, 2 and 1 blocks of the template and **0, 0, 0, 0** of a real document. Step 6 rejects a
`pattern` that is a bare literal — no character class — which the template's own text
answers. If what you mean is a section *name*, that is what `section:` is for, and it is
exempt.

Note what this implies about testing: a dry-run against the template alone cannot expose
this class, because those selectors match the template by construction. It is the
**contrast** between the two corpora that names them.

### `as: "para"` — demoting a header

```json
{ "id": "title", "style": "Tpl Title", "as": "para",
  "match": { "block": "Header", "level": 1, "index": 1 },
  "why": "in this template the chapter title is Normal 16pt bold, NOT a heading. Left as a Header it inherits Heading1's numPr and prints as section 1, shifting every real section by one." }
```

This exists because wrapping alone would not have worked: pandoc documents that
`custom-style` is **ignored** for elements whose function depends on their style, headings
included. `as: "para"` replaces the Header node with a styled paragraph, so the block both
changes type and gets the style.

That is the single most damaging structural defect this map prevents.

## Worked example — a Springer chapter

```json
"roles": [
  { "id": "title",       "style": "Tpl Title",       "as": "para",
    "match": { "block": "Header", "level": 1, "index": 1 } },

  { "id": "authors",     "style": "Tpl Authors",
    "match": { "block": "Para", "after": "title", "index": 1 },
    "why": "first paragraph after the title" },

  { "id": "affiliation", "style": "Tpl Affiliation",
    "match": { "block": "Para", "pattern": "^%d+%u" },
    "why": "affiliation lines open with a superscript index then an uppercase word" },

  { "id": "reference",   "style": "Tpl Reference",
    "match": { "block": "Para", "section": "^References" },
    "why": "every paragraph under the References heading" }
]
```

Note how each selector is anchored in something *structural* (position, section) or in a
*stable textual shape*, never in a specific string from one document. A selector that
matches "Nguyen Thi Lan" is a selector that will match nothing next month.

## How to know the map is right

Four independent checks, and they divide cleanly: the first two say whether the map is
internally coherent, the last two whether the document actually obeyed it.

* the **integrity check** in `analyzing-docx-template` step 5 — duplicate ids or names, a
  role pointing at a style that does not exist, a style no role reaches, a font on a role
  style. Run it before handing the map over; every one of these fails late and obscurely
  otherwise.
* pandoc's stderr prints one line per role — `ROLE affiliation -> Tpl Affiliation : 4
  block(s)` — whether it matched or not,
* **the `role map fully matched` gate rejects** on any required role with `0 block(s)`, and on a log with no
  `ROLE` line at all, which previously read as a pass.
* **the `role styles match the map` gate rejects** when the delivered document's role styles disagree with this file —
  a missing style, a wrong size, a wrong `basedOn`, a font. It is the only check that can
  see the style-creation step at all.

Note what that gate does **not** do: it compares the document to this map, so if the map
itself carries a wrong measurement, the gate confirms the wrong measurement faithfully. The
map is the contract; nothing audits the contract except the cluster table you copied it
from.

A role matching zero blocks is the exact failure the map exists to prevent: the content
silently reverts to body formatting and every other check still passes. So when a role
comes back zero, fix the selector. Reach for `"required": false` only when the section is
genuinely optional for this content type — a References list in a report format that
sometimes has none — and write the reason in `why`.

Conversely, a role matching far *more* blocks than you expected is also a bug: check whether
a loose `pattern` is claiming body paragraphs. Roles are applied in file order and a block
already claimed is never re-wrapped, so ordering your roles from most specific to most
general is the cheap fix.

## What does not belong in a role

* **Anything sub-paragraph.** `custom-style` is unreliable on a span
  ([jgm/pandoc#8149](https://github.com/jgm/pandoc/issues/8149),
  [#3290](https://github.com/jgm/pandoc/issues/3290)) — inline custom styles are ignored or
  duplicated. A run-in label at a different size is a post-build `officecli set` on the
  specific run, not a role.
* **A font.** See above.
* **Anything the template already carries as a named style.** If the template has a real
  `Caption` style, pandoc's `Image Caption` alias will reach it; a role would be redundant
  and would fight the style. Declaring a `styles[]` entry whose name the template already
  defines is rejected outright — run 2 redeclared `Normal` and `Normal_style`.
* **A cluster you decided not to map, left unmentioned.** Every cluster carrying real text
  is either a role or a line in `skipped` with a reason. The accounting is printed and an
  unexplained gap rejects.
