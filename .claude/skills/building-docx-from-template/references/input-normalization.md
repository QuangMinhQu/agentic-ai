# Input normalization

Read the original Markdown first and preserve it. Create a compatibility Markdown file only when
needed; link it from `content-plan.md`, list every transform, and never treat it as a secret
rewrite.

OfficeCLI's Markdown import supports headings, paragraphs, ordered/unordered lists, fenced code,
GFM pipe tables, blockquotes, thematic breaks, and common inline emphasis. At 1.0.144, links and
images degrade to visible text, table cells lose inline formatting, nested blockquotes flatten,
and some loose-list forms are not item content. Therefore inspect Markdown directly by default.

Use Pandoc only to inspect/canonicalize complex inline ASTs, display math, citations, raw blocks,
or ambiguous Markdown. It may produce temporary evidence or reviewed Markdown; it must never
write the delivery `.docx`. Equations, image relationships, or another construct beyond the
qualified profile are `UNSUPPORTED` unless a user-authorized compatibility transform is recorded.
