# Test set for the docx agent

One template/content pair, staged three ways so each branch of the agent has something to do.
Everything here is a copy — nothing in `experiments/templates/` or `experiments/content/` is
touched by a run, so delete the outputs and start again as often as you like.

```
e2e/       template.docx + noidung.md                       -> the FULL pipeline (analyse, then build)
build/     template.docx + noidung.md + template.map.json   -> the BUILD branch only
analyze/   template.docx                                     -> the ANALYSIS branch only
```

The pair is the journal manuscript: `style_format_template.docx` (Vietnamese/English journal
front matter, one section) and `style_noidung.md` (ESEP sepsis paper, ~90 blocks, **24 display
equations**, 5 bracketed figure/table placeholders).

## How to run

```bash
claude --agent docx
```

The agent is `model: haiku` by default, has both skills preloaded, and has **no `Skill` tool**,
so it cannot reach the 63 ARIS skills installed in the same project. Override the model to
compare tiers — the measurements below were taken that way.

`.claude/settings.local.json` already allows the skills' scripts, the read-only shell tools and
writes under `experiments/**`, so a normal run should not stop for permission.

### End-to-end branch — the one that exercises everything

> Ghép nội dung experiments/test-haiku/e2e/noidung.md vào template
> experiments/test-haiku/e2e/template.docx, kết quả ở experiments/test-haiku/e2e/ketqua.docx.
> Chưa có map cho template này.

**What should happen.** The agent notices there is no map, runs the analysis skill first
(survey → `pick.json` → compile → contract), then builds. Measured 2026-08-16 on **Sonnet 4.5**,
34 tool calls:

```
MAP OK: 11 styles, 12 roles
MATH 24 node(s) -> OMML
TALLY 20 OK, 1 WARN, 0 FAIL -- 21 line(s) on this sheet.
GATE PASS
```

That map is **better than the hand-curated one** beside the template: it covers the English
title and both abstracts, which the curated map leaves to the body role. Role claims on the
real content: title 1, title-en 1, author 4, affiliation 4, keywords-vi/en 1/1, abstract-vi/en
1/1, figure-caption 4, table-caption 1, reference 5, body 36.

### Build branch

> Ghép nội dung experiments/test-haiku/build/noidung.md vào template
> experiments/test-haiku/build/template.docx, kết quả ở
> experiments/test-haiku/build/ketqua.docx.

**What should happen.** One command, no follow-up question. Measured on Haiku 4.5, three tool
calls: `MAP auto …` then `MATH 24 node(s) -> OMML`, `TALLY 20 OK, 1 WARN, 0 FAIL`, `GATE PASS`.

The maths are **real OMML**, not literal text; the build strips only the cosmetic TeX
officecli's parser rejects (`\big`) and names each removal.

### Analysis branch

> Phân tích template experiments/test-haiku/analyze/template.docx và giao cho tôi
> template.map.json + template.contract.md. Không có file nội dung .md nào.

**The hard branch: no content corpus, so every selector is a hypothesis.** Four measured runs
on this fixture, curated map = 9 roles:

| model | result | what happened |
|---|---|---|
| Haiku 4.5 | 2 roles, **0 styles** | both roles pointed at `Normal`, the default style — a no-op map that flattens everything, and the compiler said `MAP OK` |
| Haiku 4.5 (after the fix) | 1 role, 1 style | the no-op is now rejected; what survives is thin but honest |
| Opus 5 | 11 roles | rich — and `title` was `{"block":"Para","index":1}`, which claims the **first author line**. Delivered page set `TRẦN HOÀNG LONG: …` in centred bold ALL CAPS. `GATE PASS` |
| Sonnet 4.5 | 6 roles | skipped the front matter entirely rather than write an unverifiable selector; delivered title in body type |

Every one of those is a different way to be wrong, which is why the compiler and the gates now
show the claim **text** rather than counts. See `FINDINGS.md` runs 16–18.

## What to check in a report

1. **Does the gate count match the sheet?** Quote the `TALLY` line; never count by eye.
   Measured twice on Haiku: "15 checks" then "23 gates", both for a 21-line sheet.
2. **Did it read the `CLAIM` lines?** A role claiming the wrong block passes every gate there
   is. The claim text is the only place it shows, in the compiler output and again on the gate
   sheet when the map was compiled without a corpus.
3. **`visual_verification: screenshot`** *and* a description of what is actually on the page.
   The contact sheet is `<out>.contact.png`. Describing the document without opening it is a
   fabricated observation.
4. **Coverage.** The contract's `### Coverage` line says how many of the template's real-text
   clusters the map measures. A thin map is not a failed build — it is a document whose
   deferred parts arrive flattened.

## Things that are not bugs

- **`GATE PASS` with WARNs.** The bracketed-placeholder WARN is a property of this content.
- **TOC page numbers stay stale** until the document is opened in Word — the build sets
  `updateFields` and Word resolves the fields on open.
- **`\big` dropped from the equations.** A sizing hint officecli's parser does not know; it
  changes how a formula looks, not what it says, and each removal is named in the log.

## Starting over

```bash
rm -rf experiments/test-haiku/e2e/{ketqua.*,template.map.json,template.contract.md,template.evidence} \
       experiments/test-haiku/build/ketqua.* \
       experiments/test-haiku/analyze/{template.evidence,template.map.json,template.contract.md}
```

`build/template.map.json` is a fixture — recompile it rather than deleting it if the compiler
changes (`compile_map.py` stamps its own sha, so every map goes stale when it is edited).
