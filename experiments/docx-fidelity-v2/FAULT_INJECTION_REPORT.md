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
| Title loses its `caps` | Per-character run-formatting comparison |
| A property is dropped on part of a line only | Per-character run-formatting comparison |
| A page break is rebuilt as a line break | Break-kind comparison |
| A preserved field region's text is corrupted | Preserved-region text comparison |
| A `PAGEREF` target bookmark goes missing | Bookmark-name collection from paragraph children |
| A table cell loses its own colour | Per-cell measured-property comparison |
| A table cell loses its own padding | Per-cell measured-property comparison |
| A recorded raw fallback's XML is tampered with | Prefix-independent XML signature |
| A raw fallback is re-serialized under a different namespace prefix | Prefix-independent XML signature (must still match) |
| Runs are merged or split without losing a property | Qualification fingerprint (must still match) |
| Where a bookmark closes changes | Qualification fingerprint (must still match; names are gated separately) |
| An equation is delivered into a template with no equation | Compile-time equation scope refusal |
| A binding is verified in bulk rather than per block | `blanket-confirmed` compile refusal |

Run with:

```bash
python3 -m unittest discover -s tests -v
```

Current result: 52 tests passed.

Two of the rows above assert that a gate does **not** fire. Run splitting and bookmark-end
position are serialization details that no writer can be expected to reproduce; a gate that
rejected them would be noise, and noise is how a real defect gets waved through. Both are
declared in the qualification artifact's `comparisonScope` rather than left implicit.

The `caps` row exists because the defect it describes actually shipped: 2,690 machine gates
passed on a reconstruction whose title had lost its capitals, and only a side-by-side look at
the two renders found it. Nothing compared run formatting on readback until then.
