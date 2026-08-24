# Execute an approved mutation policy

## Preconditions

The builder may use `hybrid-scaffold` or `managed-manuscript` only when all of these are true:

1. `template-policy.md` is explicitly `APPROVED` for the exact template identity/version.
2. The template profile records a `QUALIFIED` rehearsal for every managed zone and policy-owned
   operation on the same OfficeCLI version.
3. `content-plan.md` maps every source group and every source absence to the policy.
4. `build-plan.md` records the policy path, approval, mode, and expected post-build inventory.

Otherwise execute only `strict-slot`; never treat a populated template as an implied
whole-document replacement.

## Ownership model

The policy gives each structure exactly one owner and action:

| Owner | Allowed action | Required check |
|---|---|---|
| Preserved surface | Read only | Inventory/format invariant matches preflight |
| Managed zone | Replace/append/fill as declared | Boundaries resolve; source coverage and order match |
| Managed infrastructure | Regenerate or remove as declared | Expected post-state inventory/readback matches |
| Content-owned media | Preserve, replace from input, or remove as declared | Relationships/captions and visual audit match policy |
| Source absence | Preserve, remove, or generate as declared | The content plan cites the policy and approved source |

`generate` is never permission to invent prose, figures, or data. It needs approved supplied
content and a qualified recipe.

## Ordered execution

1. Copy/open the qualified template output and resolve every zone and preserved anchor.
2. Snapshot policy-relevant inventory: sections/carriers, headers/footers, fields, bookmarks,
   media, tables, and required formatting exemplars.
3. Install only the rehearsed V3 anchor bookmarks, when the profile calls for them.
4. Remove stale content from managed zones in the planned end-to-start order. Do not remove a
   section carrier or preserved neighbour.
5. Insert source groups and supported components; re-query all affected paths.
6. Apply qualified formatting recipes and read them back.
7. Execute policy-owned regeneration/removal only after body structure is final: for example,
   recreate a TOC, refresh/recreate heading bookmarks, or remove stale content-owned media.
8. Save/close, then run independent structural, semantic, formatting, and visual QA. Any
   repairable role delta enters the mandatory repair loop before a delivery verdict.

If an expected action cannot be performed exactly, discard the output copy and return `REJECT` or
`UNSUPPORTED`. Do not retain stale contradictory template material merely to avoid the operation.

## Required evidence

For every policy-owned action, record the input inventory, selector/recipe, resulting inventory,
and visual location. For every preserved surface, record the before/after invariant. The final QA
claim must say whether the policy was fully conformed to; a general `validate` pass is not enough.
For policy-authorized body targets, record repair authority and the iteration limit in the build
plan; never use policy ownership as authority for an unbounded global style change.
