# Document patterns

Patterns guide inspection; they never auto-classify content.

| Pattern | Common slots | Preserve carefully |
|---|---|---|
| Academic paper | title/author, abstract, main body, references | TOC, headers, section carrier |
| Cover plus report | cover fields, main body, references/appendix | cover layout, page-number restart |
| Thesis | front matter, chapters, references, appendix | TOC, distinct first/even headers, landscape sections |
| Form/signature | named fill fields only | controls, signatures, legal text, protection |
| Landscape appendix | main body, appendix table | orientation break and its carrier |

Confirm the interpretation with outline/text, physical-section readback, and rendered pages. TOC
cached headings, running headers, and decorative text are not manuscript headings. If the desired
slot intersects an unseparable field/form/signature region or a section carrier, report it
`UNSUPPORTED` rather than rebuilding the template.
