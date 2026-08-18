# DOCX Fidelity V2 fault-injection report

The unit suite exercises the mandatory failure classes from the implementation plan. All tests
must fail closed at binding/compile time or produce a verifier `REJECT`; no test relies on a
visual warning to catch a machine-readable defect.

| Injected defect | Gate exercised |
|---|---|
| Body 13 pt changed to 12 pt or 14 pt | Effective run size comparison |
| Latin/High-ANSI font slot changed | Per-slot effective font comparison |
| Reference assigned the caption recipe | Semantic role-to-recipe contract |
| Caption assigned body style/recipe | Base-style and semantic recipe contract |
| Heading loses `outlineLvl` | Paragraph semantic property comparison |
| Named style remains correct but effective size changes | Effective-format comparison independent of style name |
| Role silently falls back to body | Semantic role-to-recipe contract |
| Body is blank | Package readback `hasBodyText` gate |
| Unexpected second section | Exact section-count/placement scope gate |
| Claim count exists but semantic confirmation is absent | `verified=false` compile refusal |
| OfficeCLI response spills through `data.outputFile` | Runtime envelope parser |
| Atomic batch returns warnings without failed operations | Batch receipt parser |

Run with:

```bash
python3 -m unittest discover -s tests -v
```

Current result: 20 tests passed. The suite includes stable AST IDs, duplicate occurrence IDs,
explicit caption/reference binding, deterministic plan hashing, table-cell typography, and the
faults above.

