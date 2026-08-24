# Template profile

Status: UNSUPPORTED
Template: `../clean-inputs/style-eseps/template.docx`
Template identity: SHA-256 `0747af85067bf8c2c6f7a717115f4ce7ca09c9c324aee61041368a720a644229`
OfficeCLI version: `1.0.144`
Last updated: 2026-08-19

## Structural inventory

| Item | Count | Evidence | Notes |
|---|---:|---|---|
| Physical sections | 1 | `officecli query template.docx section --json` | A4, one column; body section properties carry it. |
| Direct body paragraphs | 137 | `get /body/p[138]` reports `p[1]..p[137]` | Policy anchors are direct p1 and p137. |
| Tables | 2 | `query table --json` | 7×5 and 2×44. |
| Fields | 26 | `query field --json` | 25 body PAGEREF + one header PAGE. |
| Bookmarks | 0 query matches | `query bookmark --json` | Old targets appear through PAGEREF instructions. |
| Body pictures | 6 | `query picture --json` | rId16–rId21. |

## Physical section and preserved regions

`/section[1]`: 21×29.7cm, margins 2/2/3/2cm, one column, grid 360. Header refs are `/header[1]`, `/header[2]`, `/header[3]`; footer refs are `/footer[1]`, `/footer[2]`, `/footer[3]`. Post-rehearsal readback matched this geometry, refs, header/footer types, content, and paraIds. The header PAGE field remained.

## Mutation authority

Policy: `template-policy.md`; approval: APPROVED; mode: `managed-manuscript`.

| Zone/operation | Stable anchors | Recipe/readback | Result |
|---|---|---|---|
| `whole-manuscript` replace | `6C31C263` through final p `7C080CD1` | Remove `tbl[2]`, `tbl[1]`, then p137→p1; add original Markdown at `/` | Batch 140/140 success; 73 source paragraphs and 2 source tables; no old body picture/field. |
| TOC/PAGEREF remove | Managed body | 25 body PAGEREF fields removed; only header PAGE remains | Structurally passed. |
| Old content media remove | Managed body | 6 body pictures → 0 | Structurally passed. |

## Support matrix

| Component | Status | Evidence | Boundary |
|---|---|---|---|
| Whole-manuscript replacement | SUPPORTED WITH REVIEW | Exact OfficeCLI rehearsal completed | No visual qualification. |
| H1/H2/H3, paragraphs, inline code | SUPPORTED WITH REVIEW | Output outline: 11 H1, 13 H2, 2 H3 | No visual hierarchy/wrapping review. |
| Bullet list | SUPPORTED WITH REVIEW | Output p29/p30 `listStyle=bullet` | No visual indent review. |
| Rectangular tables | SUPPORTED WITH REVIEW | Output tables 7×5 and 2×19; cell headers read correctly | No visual width/wrapping review. |
| Title/front matter | UNSUPPORTED FOR DELIVERY | Original title is centered 13pt caps; imported title is Heading1 18pt; author is Normal 12pt | No accepted role-format recipe or visual review. |

## Raw fallbacks

None.

## Slot rehearsal evidence and verdict

The actual supplied source is the rehearsal content and covers long text, h1/h2/h3, inline code, a bullet list, both source table shapes, references, and appendix. The structural batch preserved the section/header/footer invariant and `validate` passed. However, six OfficeCLI screenshot attempts (contact sheet and pages 1–5) all returned `No headless browser available`.

`UNSUPPORTED`: V3 qualification gate 5 / delivery QA gate 7 (render plus actual visual inspection) was not run and cannot be inferred. The approved policy does not waive that gate; no delivery is authorized.
