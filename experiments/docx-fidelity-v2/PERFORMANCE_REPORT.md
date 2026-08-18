# DOCX Fidelity V2 workspace benchmark

Measured on 2026-08-19 (Asia/Shanghai) with OfficeCLI 1.0.144. Timings are wall-clock
seconds from `run_pipeline.py`; they include process startup and OfficeCLI readback.

| Corpus | Result | Total | Profile | Parse | Bind | Compile | Execute | Verify |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `style` template + `style_noidung.md` | `LIMITED` | 19.4143 | 6.9539 | 0.0974 | 0.0392 | 0.0767 | 2.2699 | 9.9768 |
| `no_style` template + `no_style_noidung.md` | `UNSUPPORTED` | 6.6663 | 6.4493 | 0.1028 | 0.0402 | 0.0736 | — | — |
| `test` template + `test_noidung.md` | `UNSUPPORTED` | 7.8589 | 7.4747 | 0.1973 | 0.0514 | 0.1350 | — | — |
| Sonnet eval-3 unverified map | `UNSUPPORTED` | 7.3892 | 7.1210 | 0.1424 | 0.0449 | 0.0804 | — | — |

## Supported experimental build

The `style` pair produced 87 verified bindings, 485 replayable OfficeCLI operations, and 88
expected element groups. Atomic execution passed. Independent readback plus accepted HTML-render
review produced 1,758 passing gates, zero rejects, and one limitation: the source template has
not passed self-reconstruction qualification. The output is therefore benchmark evidence, not a
strict-delivery artefact.

Of the 19.4143-second timed run, profile extraction used 35.8%, execution 11.7%, and independent
verification 51.4%. Pandoc parsing, semantic binding, and compilation together used 1.1%.
OfficeCLI measurement/readback is the clear optimization target; the deterministic compiler is
not a meaningful bottleneck.

## Refusal results

- `no_style`: content contains `BlockQuote`, `CodeBlock`, list, and heading-level requirements
  without corresponding strict recipes. Its existing role map also leaves the required abstract
  role unclaimed. Compilation emitted zero operations.
- `test`: the template has two sections without an insertion-slot model and exposes the critical
  `widowControl` property without a tested V2 writer. Required heading/caption recipes are also
  absent. Compilation emitted zero operations.
- Sonnet eval-3: its unverified map does not assign a dominant body recipe. Compilation emitted
  zero operations.

## Self-reconstruction preflight

Pandoc extraction of `style_format_template.docx` produced 127 blocks. The existing reusable map
incorrectly selects the table-of-contents heading `Mục lục` as the title and leaves the required
Vietnamese-keywords role unclaimed. The hardened compiler records `REJECT`, zero operations, so
this template remains unqualified rather than being promoted on a claim-count-only result.

## V1 regression

The unchanged V1 scripts were rerun through `experiments/skill-eval/scripts/run_evals.py`.
Unit checks passed, and the build corpus matched its three stored baselines: `test` PASS,
`style` PASS, and the intentionally failing `no_style` case REJECT.
