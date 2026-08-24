# Content grouping

Build a heading tree: a heading owns following blocks until a same-or-higher heading closes it;
lower headings are children. Preamble before the first heading is a candidate front-matter group,
not default body. Labels such as Abstract, References, and Appendix are semantic candidates to
confirm from context.

Group adjacent nodes that share purpose, slot, and default role policy. Typical groups are
front-matter, abstract, main-manuscript, references, and appendix. Do not create per-paragraph
decisions for repeated body text. Keep special roles—title, author, abstract/keywords, captions,
tables, images, equations, code/quotes, and references—as explicit exceptions.

The coverage check must show that every visible top-level block belongs to a group or exception,
and that each has a target slot and supported recipe. An orphan needs review or `UNSUPPORTED`; it
may not become body by accident.
