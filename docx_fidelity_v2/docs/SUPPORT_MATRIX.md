# DOCX Fidelity V2 support matrix

Measured with OfficeCLI 1.0.144 by `probe_officecli_capabilities.py` (16 runtime checks). The JSON evidence is
`docx_fidelity_v2/officecli-capabilities.json`; this document summarizes delivery policy rather than replacing
the probe.

| Element / property family | Runtime result | Strict V2 policy |
|---|---|---|
| Paragraph style, alignment, spacing, indents, keep/pagination, outline | typed round-trip | Supported; exact/tolerance readback required |
| Run Latin/East-Asia font, size, emphasis, color | typed round-trip | Supported |
| Run complex-script effective font | typed write; effective key omitted on a direct write | Supported only when direct `font.cs` readback unambiguously establishes the effective value |
| Named paragraph style | typed round-trip | Existing template style only; V2 does not create `Tpl *` styles |
| List numbering | typed round-trip | Supported when a measured template `numId`/level recipe exists |
| Rectangular table and cell text | typed round-trip | Supported with a measured same-column-count table recipe |
| Table cell typography | typed paragraph set + independent cell readback | Supported; header/body/column recipes are verified separately |
| Equation | typed round-trip | Supported only into a template that contains an equation of its own; otherwise `UNSUPPORTED`, because there is no measured equation typography to copy. Semantic TeX commands OfficeCLI rejects (for example `\tag`) stay refused |
| Table cell typography beyond a column majority | per-cell readback and per-cell write, including the cell's own paragraph | Supported; a single highlighted row or a cell-level complex-script font is reproduced, which a column-majority recipe cannot express |
| `tblLook` conditional-formatting flags (`firstRow`, `firstColumn`, banding) | typed write records only `w:val`; the flags do not read back, and OfficeCLI re-serializes them out of a raw replacement too | `typed-lossy`; recorded as a non-critical divergence. It only changes appearance for a table style with conditional formatting |
| Multi-paragraph bookmark spans | V2 writes point bookmarks | Bookmark start names are reproduced and gated; where a bookmark closes is not |
| Picture | typed round-trip | Supported when the source asset exists; width must come from a measured recipe before qualification |
| Word field (`PAGE`, `PAGEREF`, `SEQ`, …) | typed round-trip: add, instruction and cached result readback | Supported; the instruction is compared, the cached result is only preserved, never computed |
| Table of contents | typed `toc` round-trip for a fresh field; `refresh` needs Word on Windows | A regenerated TOC carries no page numbers, so a build that regenerates one sets `updateFields` and reports the field result as `LIMITED` |
| Multi-paragraph field region (a TOC and its cached entries) | raw OOXML replay through OfficeCLI `raw-set`, field readback identical before and after | `raw-required`; allowed only as a recorded plan operation carrying the source range it came from |
| Bookmark | typed round-trip; `name` reads back | Supported; a heading whose bookmark a preserved `PAGEREF` targets must be re-declared |
| `updateFields` on the document root (path `/`, not `/document`) | typed round-trip | Supported |
| Ordered insertion (`index` on a batch `add`) | typed round-trip | Supported; the primitive that keeps a preserved region in its original place |
| One body-level section | package copy + readback | Supported |
| Multiple placement sections/front matter anchors | no V2 insertion model | `UNSUPPORTED` |
| `widowControl` in current role-map vocabulary | no tested writer path in V2 | `UNSUPPORTED` when measured as role-critical |
| Visual contact sheet | OfficeCLI HTML renderer | Generated and reviewed are separate states; sandboxed browser failure remains `UNREVIEWED` |

The initial strict boundary intentionally rejects block kinds or formatting for which a template
has no exemplar. `normalized-styles` may be extended later, but it must not weaken these strict
decisions.
