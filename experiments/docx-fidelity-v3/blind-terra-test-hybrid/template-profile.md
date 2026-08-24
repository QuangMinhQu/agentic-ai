# Template profile

Status: REPAIRABLE (visual qualification blocked)  
Template: `../clean-inputs/test-computer-vision/template.docx`  
Template identity: SHA-256 `3f758c8dde1764e339ad09023b40be21df9928dfa26e098ea3e3be6198882b60`  
OfficeCLI version: `1.0.144`  
Last updated: 2026-08-19

## Structural inventory

| Item | Count | Evidence command | Notes |
|---|---:|---|---|
| Physical sections | 2 | `officecli query … section --json` | preserved two-section document |
| Paragraphs | 57 source / 93 rehearsal | `officecli view … stats --json` | source had populated stale zones |
| Tables | 1 source / 9 rehearsal | `officecli query … table --json` | 1 stale abbreviation table; 8 imported GFM tables plus source count verified by outline/query |
| Fields/TOC | 17 source / 2 rehearsal | `officecli query … field --json` | 15 stale PAGEREF removed; two header/footer PAGE fields remain |
| Bookmarks | query reported 0 top-level | `officecli query … bookmark --json` | body bookmark spans were removed with stale body |
| Media | 1 source / 0 rehearsal | `officecli view … outline` | old body image removed with its paragraph |

## Physical sections

| Section | Break/carrier | Geometry | Header/footer refs | Semantic interpretation | Evidence |
|---:|---|---|---|---|---|
| 1 | carrier `49349C0D` reports `sectionBreak: nextPage` | 21×29.7cm; margins 2.5/2/3.5/1.5cm; lowerRoman start 1 | `/header[2]`, `/header[1]`, `/footer[1]` | cover/front matter | source/rehearsal `query section`, `get 49349C0D` |
| 2 | `oddPage` section | 21×29.7cm; margins 2.49/2.01/3.5/1.5cm | `/header[3]` | manuscript | source/rehearsal `query section` |

## Mutation authority

Policy: `template-policy.md`  
Approval: APPROVED  
Mode: hybrid-scaffold

| Managed zone/operation | Anchors | Ownership action | Rehearsal/readback | Status |
|---|---|---|---|---|
| stale-front-matter | `7D417905`–`51F31B06`; next `49349C0D` protected | remove | all stale text/table/PAGEREF fields removed; carrier and two sections retained | REPAIRABLE pending visual evidence |
| manuscript-body | `04C2E2D0`–`3F0FE4AF`; predecessor carrier protected | replace | old content removed; original Markdown import yields expected heading tree and 9 tables total | REPAIRABLE pending visual evidence |

## Preserved regions

| ID | Region/anchor | Reason preserved | Readback check |
|---|---|---|---|
| cover | all paragraphs before `7D417905` | policy-owned cover | rehearsal text retains all 16 pre-carrier paragraphs/text |
| carrier | `49349C0D` | section infrastructure | `get` reports `sectionBreak: nextPage`; `query section` remains 2 |
| headers/footers | section reference paths | policy owned | exact source/rehearsal refs match |
| global inventories | styles/theme/numbering | policy owned | no style/theme/numbering mutation command issued |

## Role exemplars

| Role/component | Stable path | Clone-safe? | Typed recipe | Readback evidence | Visual specimen | Repair scope | Reason |
|---|---|---|---|---|---|---|---|
| H1 | `051169A1` | no clone used | imported heading semantic style; measured 14pt/bold/center/6pt-before/1.5x baseline | `get` source H1 | blocked: exact screenshot error below | imported H1s only | real old body H1 |
| H2 | `05E2D782` | no clone used | imported heading semantic style; measured 14pt/bold/justify/6pt-before/1.5x baseline | `get` source H2 | blocked | imported H2s only | real old body H2 |
| H3 | `15D7D3CD` | no clone used | imported heading semantic style; measured 14pt/bold/italic/justify/6pt-before/1.5x baseline | `get` source H3 | blocked | imported H3s only | real old body H3 |
| reference | `3F0FE4AF` | no clone used; it carries bookmark/hyperlink | measured list/reference formatting only if needed | `get` source reference | blocked | imported references only | real old reference |
| table | source `tbl[1]` (stale owned) | no clone used | imported rectangular GFM table path; query rows/cells | `query table` rehearsal | blocked | imported tables only | table structure is policy-permitted |

## Role fidelity and repair eligibility

| Role/component | Expected typed baseline | Visual baseline status | Scoped target recipe | State |
|---|---|---|---|---|
| headings/body/tables/references | measured exemplars above; direct per-target repair only | `BLOCKED — VISUAL BACKEND`: `No headless browser available. Install Chrome/Edge/Chromium or Firefox, or pip install playwright && playwright install chromium. Last error: no headless backend available` | use only newly imported paragraph/table IDs after carrier | REPAIRABLE |

## Component support matrix

| Component | Status | Slot/exemplar | Writer/readback path | Review boundary |
|---|---|---|---|---|
| headings/paragraphs | REPAIRABLE | manuscript-body / old heading exemplars | Markdown import; outline/query | visual backend unavailable |
| rectangular GFM tables | REPAIRABLE | manuscript-body / table query | Markdown import; `query table` | visual backend unavailable |
| references | REPAIRABLE | manuscript-body / `3F0FE4AF` | Markdown import; paragraph query | visual backend unavailable |
| stale front matter/body media | REHEARSED | managed-zone paths | `remove` each bounded element | visual backend unavailable |

## Slot rehearsal evidence

| Slot | Sentinel coverage | Structural/preservation result | Render reviewed | Result |
|---|---|---|---|---|
| both managed zones | actual supplied long Markdown, headings, H3, 8 tables, 13 references | validate 0 errors; sections/carrier/cover retained; stale fields/table/media gone | no; exact required screenshot yielded `no_screenshot_backend` | visual qualification blocked |

## Qualification verdict

The approved hybrid policy has a safe, rehearsed OfficeCLI structural recipe and preservation proof. It cannot be `QUALIFIED` or authorize a visual fidelity claim because the required screenshot backend is unavailable. The correct status is `REPAIRABLE` with visual review blocked, not unsupported.
