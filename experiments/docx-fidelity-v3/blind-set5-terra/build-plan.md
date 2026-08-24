# Build plan

Status: REJECTED
Last updated: 2026-08-19

## Inputs and output

- Template: `../../test-haiku/set5/template.docx`
- Template profile: `template-profile.md` (UNSUPPORTED)
- Content plan: `content-plan.md`
- Output copy: `output/document.docx` (not created)

## Preconditions

Failed. The requested H1/H2/H3, body, and list components are not qualified at template fidelity.

## Preserved invariants

Would preserve form/cover through `73840A23`, the `43FAD936` section carrier, both PAGE fields, headers/footers, and template media. The rehearsal proved structural preservation only.

## Anchors

| Slot | Anchor | Resolution check | Valid until |
|---|---|---|---|
| main-manuscript | unique `73840A23` and `43FAD936` | Rehearsed successfully | Structural replacement only; not delivery-authorized |

## Ordered mutation phases

No delivery mutation was authorized. The rehearsed (non-delivery) sequence was: copy → open → Markdown import after `73840A23` → remove the old slot content in reverse order → close → validate/readback → render/audit.

## OfficeCLI batches

The rehearsal removal batch contained 19 successful removes, including the old template instruction table, all bounded within the explicitly tested slot. No batch is authorized for `output/document.docx`.

## Rollback/retry rule

Do not create a delivery output. Discard any attempted output and re-profile only after a scoped typed formatting writer path has been demonstrated without changing preserved cover content.

## Execution result

REJECTED before output copy/mutation. This is a gate result, not an omission.
