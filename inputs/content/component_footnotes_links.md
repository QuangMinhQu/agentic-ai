# Footnotes and Hyperlinks Component Fixture

## Purpose

This fixture tests footnote placement inside a paragraph, multiple independent notes, an external
hyperlink, and an internal cross-reference target.

## Evidence and Navigation

OfficeCLI capability documentation is the primary implementation reference.[^officecli] The external
project homepage is [OpenAI](https://openai.com/), which should remain a clickable hyperlink instead
of visible URL text.

The following statement has a second note at a different location.[^second] The reader should also be
able to navigate to the [test procedure](#test-procedure) within this document.

## Test Procedure

1. Insert the first footnote reference immediately after the implementation-reference sentence.
2. Insert the second reference immediately after the statement that introduces it.
3. Preserve both footnote bodies and the external and internal hyperlink targets.

[^officecli]: This note exists to test a footnote reference anchored inside a normal paragraph.
[^second]: This is a separate note used to verify ordering and independent note text.
