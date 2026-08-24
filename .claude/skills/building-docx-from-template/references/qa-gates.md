# QA gates

| Gate | Required evidence |
|---:|---|
| 0 Scope/content integrity | Correct inputs, originals unchanged, coverage, authorized transforms, no sentinels/placeholders. |
| 1 Preconditions | Correct profile/version, qualified slots/zones, approved policy when needed, unique anchors, supported components, no untested raw. |
| 2 Execution integrity | Output is a copy, actions match plan, warnings/rollback recorded, save/close completed. |
| 3 Schema/issues | `officecli validate` and `officecli view … issues --json`; schema/critical issue rejects. |
| 4 Structural policy conformance | Preserved sections/geometry/header-footer/styles/numbering/theme and their invariants; policy-owned fields/TOC/bookmarks/media match the declared regenerated/removed/preserved post-state; no unexpected blanks. |
| 5 Semantic structure | Text/order/outline/group boundaries and special-role/list/table/image/equation placement. |
| 6 Formatting readback | Every special role/exception, heading, table header, and raw target; role-fidelity delta ledger and representative repeated body sampling. A repairable delta must enter the repair loop. |
| 7 Visual audit | Render review for hierarchy, wrapping, clipping, pagination, lists, tables, captions, references, headers/footers, section transitions, and every repaired role specimen. A repairable mismatch must enter the repair loop. |
| 8 Delivery claim | `QA VERIFIED` only after 0–7 pass; `FORMALLY VERIFIED` needs extra exhaustive evidence. |

For every managed-zone boundary, regenerated surface, and repaired role, include a targeted visual
inspection using `officecli view <output.docx> screenshot`. If that screenshot operation is
unavailable, record `BLOCKED — VISUAL BACKEND`, retain output plus `fidelity-delta.md`, and
dispatch it to an approved visual environment. This is neither PASS nor template `UNSUPPORTED`.
Render all pages full-size for short documents; otherwise inspect a contact sheet, representative
full-size pages, and all section transitions. After a visual fix, rerun every affected structural,
formatting, and visual gate. `NOT RUN` never implies `PASS`.
