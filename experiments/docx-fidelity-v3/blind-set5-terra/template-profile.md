# Template profile

Status: UNSUPPORTED
Template: `../../test-haiku/set5/template.docx`
Template identity: SHA-256 `a8cfc96cb85863bad83ff81bbfe2e6ed9996fb39f2053d3a4943102b4c84b781`
OfficeCLI version: `1.0.144`
Last updated: 2026-08-19

## Structural inventory

| Item | Count | Evidence command | Notes |
|---|---:|---|---|
| Physical sections | 2 | `officecli query … section --json` | A4 portrait; section 2 follows a next-page carrier. |
| Body paragraphs | 30 | `officecli view … stats --json`; `view … text` | Form/cover, prompt/instruction region, and carriers. |
| Tables | 1 | `officecli query … table --json` | Two-column, borderless instruction table inside candidate manuscript region. |
| Fields/TOC | 2 / 0 | `officecli query … field --json` | PAGE fields; one cached and one unevaluated. |
| Bookmarks | 0 | `officecli query … bookmark --json` | No pre-existing bookmark anchor. |
| Media | 1 image | `officecli view … outline` | Not in the editable manuscript region. |

## Physical sections

| Section | Break/carrier | Geometry | Header/footer refs | Semantic interpretation | Evidence |
|---:|---|---|---|---|---|
| 1 | Initial | A4, top/bottom/left/right `1.5/2/3/1.5cm` | header `/header[1]`, footer `/footer[1]` | Form plus manuscript | `query section --json` |
| 2 | `nextPage` carrier `/body/p[@paraId=43FAD936]` | Same A4 geometry | inherited/no explicit refs returned | Empty trailing section | `get` carrier and `query section --json` |

## Preserved regions

| ID | Region/anchor | Reason preserved | Readback check |
|---|---|---|---|
| cover-form | Paragraphs through `Nội dung:` (`73840A23`) | Form fields and cover typography | text/readback before the slot unchanged in rehearsal |
| section-carrier | `43FAD936` | Carries the next-page section break and geometry | both sections and geometry identical after rehearsal |
| fields | `/field[1]`, `/field[2]` | PAGE fields | field inventory remained 2 after rehearsal |
| header-footer | `/header[1]`, `/footer[1]` | Running/header/footer infrastructure | section references and footer field retained |
| media | template image | Template media | no image mutation performed |

## Semantic slots

| Slot | Physical section | Start/end anchors | Mode | Allowed components | Preserved neighbours | Rehearsal |
|---|---:|---|---|---|---|---|
| main-manuscript | 1 | insert after unique `73840A23` (`Nội dung:`); stop before carrier `43FAD936` | replace | Markdown headings, paragraphs, unordered/ordered lists **only if visual fidelity qualifies** | cover/form before; carrier, section 2, fields and media after/outside | Structural mutation passed; formatting qualification failed. |

## Role exemplars

| Role/component | Stable path | Clone-safe? | Recipe | Readback evidence | Reason |
|---|---|---|---|---|---|
| Top-level manuscript heading | `2B85C6C5` | Not used | Measured direct properties: Normal, TNR 14pt bold, justify, exact 17pt, outline level 2 | `get` showed the template heading | Existing exemplar is safe to inspect but no bulk scoped writer path was proven. |
| Body | `46274D41` | Not used | Measured direct properties: TNR 14pt, justify, exact 17pt | `get` showed 14pt direct formatting | Imported Markdown body resolves to 11pt instead. |
| Prompt list | `2F181A07` | Not used | No delivery recipe | Template uses visible hyphens rather than a native list exemplar | Imported native lists work structurally, but a template-consistent list format was not proven. |

## Component support matrix

| Component | Status | Slot/exemplar | Writer/readback path | Review boundary |
|---|---|---|---|---|
| Contiguous structural replacement | SUPPORTED WITH REVIEW | `main-manuscript` | `add … markdown --after p[@paraId=73840A23]`, reverse `remove` batch, `validate`, section/field query | Must retain visual acceptance. |
| H1/H2/H3 | UNSUPPORTED | Template heading inspected | Markdown import creates native heading paragraphs but warns `Heading1`/`Heading2`/`Heading3` do not exist in the styles part | Rendered headings are substantially larger than the template exemplar. |
| Body paragraphs | UNSUPPORTED | Template body inspected | Markdown import readback resolves to 11pt; selector `p[style=Normal]` changed preserved cover title from 15pt to 14pt | No safe scoped bulk normalization was proven. |
| Native bullets / ordered lists | UNSUPPORTED | No native template exemplar | Import preserved `listStyle=bullet` and `listStyle=ordered` | Their 11pt/default body format is not accepted template fidelity. |
| Tables/images/equations/code/quotes | NOT REQUESTED | — | — | None occur in supplied Markdown. |

## Raw fallbacks

None.

## Slot rehearsal evidence

| Slot | Sentinel coverage | Structural/preservation result | Render reviewed | Result |
|---|---|---|---|---|
| main-manuscript | Actual supplied long content: all heading levels, body overflow, bullets, and ordered list | 19 reverse-order removals committed; validation passed; sections remained 2; fields remained 2; table removed only as part of replacement region | Contact sheet and full page 1 reviewed | UNSUPPORTED: visual format did not match the measured template roles; trailing blank section page also requires acceptance. |

## Known limitations

- A mutation is persisted only when the OfficeCLI resident document is explicitly closed in the same CLI session. This was accounted for in the rehearsal.
- PDF export was unavailable (`No exporter plugin found for .docx → .pdf`); PNG HTML-render screenshots were generated and reviewed instead.
- The retained section-2 carrier renders a blank trailing page in the rehearsal. It was not removed because it is preserved infrastructure.

## Qualification verdict

`main-manuscript` is structurally profiled and its insertion/removal boundary is rehearsed, but it is **not QUALIFIED** for delivery. The actual requested component mix cannot be formatted to the template through a proven, scoped OfficeCLI recipe without changing preserved cover content. Build authorization is therefore denied.
