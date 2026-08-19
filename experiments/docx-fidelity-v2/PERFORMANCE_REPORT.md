# DOCX Fidelity V2 workspace benchmark

Measured on 2026-08-19 (Asia/Shanghai) with OfficeCLI 1.0.144. Timings are wall-clock
seconds from `run_pipeline.py`; they include process startup and OfficeCLI readback. Every
run below is a cold run: nothing is cached between stages yet.

| Run | Result | Total | Profile | Self-content | Parse | Bind | Compile | Execute | Verify |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `style` self-reconstruction | `PASS` | 19.4004 | 3.5564 | 1.5914 | 0.2558 | 0.0725 | 0.1650 | 3.6475 | 10.1112 |
| `style` template + `style_noidung.compat.md` | `PASS` | 14.4490 | 3.3698 | — | 0.1315 | 0.0510 | 0.1091 | 2.9247 | 7.8624 |
| `style` template + `style_noidung.md` | `UNSUPPORTED` | 1.4979 | 1.2562 | — | 0.1014 | 0.0415 | 0.0984 | — | — |
| `no_style` template + `no_style_noidung.md` | `UNSUPPORTED` | 2.8044 | 2.6008 | — | 0.0887 | 0.0405 | 0.0741 | — | — |
| `test` template + `test_noidung.md` | `UNSUPPORTED` | 3.0852 | 2.6502 | — | 0.1988 | 0.0558 | 0.1800 | — | — |

## The qualified run

`style_format_template.docx` rebuilds itself: 1,191 atomic OfficeCLI operations, 4,067 machine
gates passing with zero rejects and zero limitations, and an accepted side-by-side visual
review. `qualify_template_v2.py` issues `qualified=true` on nineteen gates. The detail, including
the three fidelity defects the new gates caught, is in `QUALIFICATION_REPORT.md`.

Of the 19.40-second run, independent verification uses 52.1%, execution 18.8% and profile
extraction 18.3%. Self-content extraction is 8.2%; Pandoc parsing, binding and compilation
together are 2.5%. OfficeCLI measurement and readback remain the whole cost; the deterministic
compiler is not a bottleneck. The latest verifier measurement is 10.11 s with per-character run
comparison, per-cell comparison, field/TOC/bookmark readback and raw-fallback readback; timing
still varies between cold runs, so optimization should be judged against repeated measurements.

The earlier `LIMITED` benchmark of this template (19.41 s, 485 operations, 1,758 gates) is
superseded. That build was not delivery evidence: it ran with `--allow-unqualified`, it wrote
equations into a template that has none, and its gates never compared run formatting.

## Strict content build

The equation-free compatible fixture `style_noidung.compat.md` is the first strict content-build
`PASS`: 78/78 semantic bindings are reviewed, the compiler emits 443 operations for 79 expected
groups, all 2,246 machine gates pass, and the six-page render is visually accepted. Its 14.449 s
cold run is dominated by verification (54.4%), profile extraction (23.3%) and execution (20.2%).
The original `style_noidung.md` is unchanged as the V1/boundary baseline.

## Refusal results

The three original corpus builds refuse before any operation runs, each for a concrete reason.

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

No original template in this corpus contains an equation, and all three original content files
do. The compatible fixture proves that equation-free content inside `style`'s measured support
boundary can be delivered strictly; equation-bearing input still requires an equation-bearing
template and is deliberately refused here.

## V1 regression

The V1 scripts under `.claude/skills/*/scripts/` are byte-identical to checkpoint `ddcdc3c`.
Rerunning the V1 build corpus reproduced its three stored baselines: `style` GATE PASS,
`test` GATE PASS, and the intentionally failing `no_style` case GATE REJECT.
