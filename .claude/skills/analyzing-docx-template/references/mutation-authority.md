# Mutation authority

## Purpose

Mutation authority is an explicit contract that says which template structures are protected and
which the builder owns. It prevents two opposite failures: rejecting a reusable populated
manuscript merely because it has live Word infrastructure, and deleting that infrastructure
without authority.

The authority comes from the request or a reviewed `template-policy.md` supplied with the
template. An analyzer may draft a proposed policy from evidence, but it is not build authority
until the user accepts it. Absence of a complete policy means `strict-slot` only.

## Authority modes

| Mode | Builder may mutate | Required boundary |
|---|---|---|
| `strict-slot` | Only named semantic slots | Start/end anchors for every slot |
| `hybrid-scaffold` | Named managed zones; every other region stays preserved | Anchors and ownership for each zone |
| `managed-manuscript` | The declared manuscript body, including stale body-owned structures | Body start/end anchors plus an explicit preserved surface map |

`managed-manuscript` is not whole-file permission. Section carriers/properties, geometry,
headers/footers, theme, and any item listed as preserved remain infrastructure unless the policy
explicitly transfers ownership.

## Required policy fields

```yaml
mode: strict-slot | hybrid-scaffold | managed-manuscript
template_identity: optional SHA-256 or reviewed template version

preserve:
  - section_geometry
  - headers_and_footers
  - cover_page

managed:
  - main_body
  - tables
  - references

zones:
  - id: manuscript
    start: unique verified anchor
    end: unique verified anchor
    operation: replace | remove | append-before | append-after | fill-placeholder
    components: [heading, paragraph, list, table]

fields_and_bookmarks:
  toc: preserve | regenerate | remove
  heading_bookmarks: preserve | regenerate | remove
  other_bookmarks: preserve | regenerate | remove

media:
  content_owned: preserve | replace-from-input | remove
  template_owned: preserve

source_absences:
  cover: preserve | remove | generate
  conclusion: preserve | remove | generate
  figure_list: preserve | remove | regenerate

acceptance:
  required_checks: [validate, structural_readback, visual_qa]
```

Every non-preserved structure must have an ownership decision: `preserve`, `replace`,
`regenerate`, `remove`, or `generate`. `generate` requires an approved source of content and a
qualified recipe. A policy may list component-specific exceptions, but vague phrases such as
"clean up the old paper" are invalid.

## Qualification rules

1. Resolve each managed-zone boundary on a rehearsal copy and prove it is unique.
2. Inventory protected and managed fields, bookmarks, relationships, media, and section carriers
   before any operation.
3. Rehearse the policy's actual operation: remove stale managed material, insert sentinels, and
   execute every required regeneration/removal recipe.
4. Re-query the copy. Preserved inventory must match its permitted invariant; managed inventory
   must match the policy's expected post-state.
5. Render and inspect the transition at each managed-zone boundary and every regenerated surface.

Stop as `UNSUPPORTED` when a policy is incomplete, a zone conflicts with a preserved structure,
or an owned operation has no rehearsed OfficeCLI/readback path. Never convert a proposed policy
into permission during a build.
