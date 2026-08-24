# Template analysis

## Identity and capability

- Input copy: `inputs/template.docx`; rehearsal copy: `work/rehearsal.docx`.
- SHA-256: `3f758c8dde1764e339ad09023b40be21df9928dfa26e098ea3e3be6198882b60`.
- OfficeCLI: `1.0.144`.
- Inspection commands: `officecli view ... outline`, `stats --json`, `query ... section|paragraph|table|field|bookmark --json`, `validate`, `view ... issues --json`.
- Baseline render: `render/template-contact.png`, using `officecli view work/rehearsal.docx screenshot --grid auto --out render/template-contact.png --json`; render succeeded and was visually inspected.

## Inventory evidence

The template has 2 physical sections, 57 body paragraphs, 1 table, 1 inline image, and 17 fields. The outline exposes a report cover/front matter, stale front matter, a manuscript body with heading exemplars, a stale conclusion/reference area, and a final preserved section transition. Section 1 is A4 portrait with 2.5/2/3.5/1.5 cm margins, lower-Roman numbering, title-page behavior, and header/footer references `/header[2]`, `/header[1]`, `/footer[1]`. Section 2 is an odd-page A4 portrait section with the same effective margins, title-page behavior, and `/header[3]`.

## Authority and boundaries

The supplied policy is APPROVED for this exact template identity and authorizes `hybrid-scaffold`. The managed zones are `stale-front-matter` (remove from paraId `7D417905` through `51F31B06`, preserving carrier `49349C0D`) and `manuscript-body` (replace from `04C2E2D0` through `3F0FE4AF`). The cover before `7D417905`, both sections, headers/footers, theme/styles/numbering, and all non-owned bookmarks are preserved.

## Candidate role exemplars

Typed readback identified qualified semantic exemplars: Heading 1 (14pt Times New Roman, bold, centered, 6pt before, 1.5x line spacing), Heading 2 (14pt Times New Roman, bold, justified, 6pt before, 1.5x), Heading 3 (14pt Times New Roman, bold italic, justified, 6pt before, 1.5x), body Normal (14pt Times New Roman, justified, 4pt before, 1.5x, 28.35pt first-line indent), List Paragraph (14pt Times New Roman, justified, 4pt before, 1.5x, ordered list/hanging indent), and the existing 2-column centered banded table (`/body/tbl[1]`, 11x2, fixed layout). Existing figure/caption fields and picture are policy-owned stale content and are not output exemplars.

## Support and limitations

OfficeCLI Markdown import supports the supplied headings, paragraphs, GFM pipe tables, and ordinary inline text. The content contains 11 headings, multiple tables, paragraphs, and a references section; no images, fenced code, equations, or Markdown hyperlinks were detected. Table-cell inline formatting is not needed. The import path does not prove role fidelity, so imported roles are REPAIRABLE within `manuscript-body` and must be typed-read back and repaired if needed.

## Rehearsal requirement

The build operation must be rehearsed on `work/rehearsal.docx`: resolve policy anchors, remove managed ranges from end to start without removing the section carrier, insert a long sentinel Markdown group covering headings/body/list/table, re-query, validate, inspect fields/bookmarks/sections, and render. The rehearsal is disposable and is not a delivery artifact.

## Qualification verdict

The policy operation rehearsal succeeded on OfficeCLI 1.0.144: 41 end-to-start removals succeeded, the section carrier `49349C0D` remained, both sections and header/footer references were unchanged, stale fields/bookmarks/media/table were absent, a sentinel heading/body/list/table group was inserted after the carrier, validation passed, and the rehearsal render was visually inspected. `QUALIFIED` is limited to the named managed zones and supported Markdown component set; no other template mutation is authorized.
