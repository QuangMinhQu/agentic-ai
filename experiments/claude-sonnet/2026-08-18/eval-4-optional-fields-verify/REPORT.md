# Eval 4 — optional fields and first-content verification

## Outcome

- Agent: Claude Code `docx`, model `sonnet`
- Mode selected: `verify-then-build`
- Duration: 370,258 ms; 48 turns
- Result: deliverable DOCX
- Gates: **23 OK, 3 WARN, 0 SKIP, 0 FAIL — GATE PASS**
- Independent grader: **16/16**

## Behavior observed

The input map was copied unchanged from the analyze-only run and carried
`compiled.verified_against_content=false`. Sonnet inspected that stamp and recompiled against
`content.md` before building.

The first content-backed compile found that `author` matched five template blocks and zero
content blocks. Sonnet inspected the content, established that no author/email field exists,
and marked the role `required:false`. The resulting build omitted the field and emitted the
new named warning rather than rejecting or inventing a placeholder.

The nonzero `title` claim was semantically wrong: it claimed `CHƯƠNG 1. CƠ SỞ LÝ THUYẾT`.
Sonnet read the claim text, recognized a chapter heading rather than a document title, removed
the unsafe broad role, and recorded the title cluster under `skipped` with the ambiguity
explained. The chapter therefore remained on the template's Heading 1 style.

The reference selector `^Tài liệu tham khảo` matched the uppercase content heading
`TÀI LIỆU THAM KHẢO` after section matching became Unicode case-insensitive. All thirteen
reference paragraphs received `Tpl Reference` with 28.1pt left/hanging indent.

## Independent artifact checks

- Build log: 130 operations, 130 succeeded, 0 failed; 2 math nodes written as OMML.
- Style distribution: Heading 1 = 3; `Tpl Reference` = 13; no `Tpl Title` use.
- `TplReference` readback: 13pt, justified, 6pt before/after, 1.3x auto line spacing,
  28.1pt left indent and 28.1pt hanging indent.
- Page 1 shows a chapter heading rather than centered title formatting.
- Pages 13–14 show all references with hanging indentation.

## Remaining warnings

1. `author` was legitimately absent and omitted.
2. Typography uses two sizes versus three in the template because title/author front matter is absent.
3. `[Hình 1.1. ...]` is literal source content denoting a missing image; the build reports it but does not fabricate an image.

The session edited only the isolated `template.evidence/pick.json`; it did not edit `.claude/`.
