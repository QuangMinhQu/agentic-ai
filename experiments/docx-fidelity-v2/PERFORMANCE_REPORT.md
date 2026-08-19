# DOCX Fidelity V2 workspace benchmark

Measured on 2026-08-19 (Asia/Shanghai) with OfficeCLI 1.0.144. Timings are wall-clock
seconds from `run_pipeline.py`; they include process startup and OfficeCLI readback. Every
run below is a cold run: nothing is cached between stages yet.

| Run | Result | Total | Profile | Self-content | Parse | Bind | Compile | Execute | Verify |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `style` self-reconstruction | `PASS` | 17.1974 | 3.0413 | 1.4157 | 0.1288 | 0.0490 | 0.1687 | 3.1877 | 9.2073 |
| `style` template + `style_noidung.md` | `UNSUPPORTED` | 1.4979 | 1.2562 | — | 0.1014 | 0.0415 | 0.0984 | — | — |
| `no_style` template + `no_style_noidung.md` | `UNSUPPORTED` | 2.8044 | 2.6008 | — | 0.0887 | 0.0405 | 0.0741 | — | — |
| `test` template + `test_noidung.md` | `UNSUPPORTED` | 3.0852 | 2.6502 | — | 0.1988 | 0.0558 | 0.1800 | — | — |

## The qualified run

`style_format_template.docx` rebuilds itself: 1,191 atomic OfficeCLI operations, 4,067 machine
gates passing with zero rejects and zero limitations, and an accepted side-by-side visual
review. `qualify_template_v2.py` issues `qualified=true` on twenty gates. The detail, including
the three fidelity defects the new gates caught, is in `QUALIFICATION_REPORT.md`.

Of the 17.20-second run, independent verification uses 53.5%, execution 18.5% and profile
extraction 17.7%. Self-content extraction is 8.2%; Pandoc parsing, binding and compilation
together are 2.0%. OfficeCLI measurement and readback remain the whole cost; the deterministic
compiler is not a bottleneck. The verifier grew from 9.98 s to 9.21 s while gaining per-character
run comparison, per-cell comparison, field/TOC/bookmark readback and raw-fallback readback,
because it no longer re-renders a screenshot it was given.

The earlier `LIMITED` benchmark of this template (19.41 s, 485 operations, 1,758 gates) is
superseded. That build was not delivery evidence: it ran with `--allow-unqualified`, it wrote
equations into a template that has none, and its gates never compared run formatting.

## Refusal results

All three corpus builds now refuse before any operation runs, each for a concrete reason.

- `style` + `style_noidung.md`: 16 blocks carry display or inline equations. The template
  contains no equation of its own, so there is no equation typography to measure and strict
  mode will not use the writer's default. The 87 role-map claims themselves are reviewed and
  verified, and three were corrected during review: the English title had been claimed as a
  level-1 heading, and both abstracts as body text.
- `no_style`: content contains `BlockQuote`, `CodeBlock`, list and heading-level requirements
  without corresponding strict recipes.
- `test`: the template has two sections without an insertion-slot model and exposes the critical
  `widowControl` property without a tested V2 writer; it also has a body-level `w:bookmarkEnd`
  the analyzer cannot account for.

No template in this corpus contains an equation, and all three content files do. A strict
content-build `PASS` therefore needs either an equation-bearing template or equation-free
content; it is not blocked by the engine.

## V1 regression

The V1 scripts under `.claude/skills/*/scripts/` are byte-identical to checkpoint `ddcdc3c`.
Rerunning the V1 build corpus reproduced its three stored baselines: `style` GATE PASS,
`test` GATE PASS, and the intentionally failing `no_style` case GATE REJECT.
