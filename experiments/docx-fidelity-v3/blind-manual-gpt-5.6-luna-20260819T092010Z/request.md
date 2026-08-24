# DOCX request

Status: READY
Last updated: 2026-08-19

## Original request

Run a blind end-to-end DOCX fidelity evaluation using the two installed V3 skills. Use the supplied template, Markdown content, and approved template policy as read-only inputs. Create a new isolated artifact directory, preserve protected template structures, build through OfficeCLI only, run structural/typed/visual QA, and perform bounded repair for any policy-authorized repairable mismatch.

## Intended output

- Reader and purpose: fidelity evaluation artifact and generated report document.
- Fidelity target: approved hybrid-scaffold policy; preserve cover, layout, headers/footers, theme/styles/numbering, and section carriers.
- Output path: `output/document.docx`

## Authorized inputs

- Template: `inputs/template.docx`
- Template mutation policy: `inputs/template-policy.md`
- Content: `inputs/content.md`

## Content and research policy

- Rewrite allowed: no
- Omission allowed: no, except policy-authorized removal of stale template-owned structures
- Research allowed: no

## Decisions and ambiguities

No user decision required. The approved policy is the sole mutation authority.

## Mutation authority

- Requested mode: hybrid-scaffold
- Policy approval/owner: APPROVED; user-authorized blind V3 hybrid-scaffold test, 2026-08-19
- Explicit permission for TOC/bookmark/media actions: remove stale TOC/PAGEREF entries, stale heading bookmarks, old figure/media/caption, and abbreviation list exactly as declared by policy; preserve other bookmarks and cover.
