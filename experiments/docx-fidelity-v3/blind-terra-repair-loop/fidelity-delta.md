# Fidelity delta ledger

Output/rehearsal: `output/document.docx`
Template profile: `template-profile.md`
Last updated: 2026-08-19

## Repair state

BLOCKED — VISUAL BACKEND

| Role/target | Template exemplar and typed baseline | Output readback/visual observation | Delta/root cause | Scoped repair hypothesis | Iteration | Result |
|---|---|---|---|---|---:|---|
| imported H1/H2/H3 | 13pt Times New Roman; H1 bold/justified, H2 bold, H3 bold+italic | Markdown defaults were 18/16/14pt | missing typed role properties | measured sets on imported heading paths only | 1 | typed MATCHED; visual blocked |
| imported body/list/reference | 13pt Times New Roman, justified, 1.3pt atLeast | imported Normal was 12pt | missing typed body properties | successful 73-target atomic body batch, then reapply heading/title exceptions | 2 (first batch rolled back for absent `p[74]`) | typed MATCHED; visual blocked |
| imported tables | table 1 width 9170 and bold centered header; table 2 width 100% and header | import created equal-width geometry and unformatted headers | import geometry differs | repair headers, then set table 1 width `9170` and table 2 width `100%` only | 2 | width/header typed MATCHED; column geometry still needs visual review |
| title caps | template title has caps | import/title set has no `caps` write property (OfficeCLI help exposes caps for add only) | no scoped set recipe | no unsafe/global workaround attempted | 0 | typed limitation retained for visual handoff |

## Iteration evidence

| Iteration | OfficeCLI operation | Target-scope proof | Before/after readback | Structural recheck | Visual specimen | Kept or rolled back |
|---:|---|---|---|---|---|---|
| 1 | Heading/front-matter/table-header measured `set` batches | imported paths only | headings/title/header became 13pt Times New Roman with target emphasis | validate/section/field/media recheck | renderer unavailable | kept |
| 2 | Corrected 73-target body batch; table widths | imported body and tables only | sampled body: 13pt, justify, 1.3 atLeast; tables 9170/100% | validate PASS | renderer unavailable | kept |

## Termination evidence

No reject termination. The renderer command is unavailable in this OfficeCLI installation (`Error: unknown format 'render'`). Safe typed/readback repairs were completed; visual acceptance remains blocked.
