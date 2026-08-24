# Placement and mutation

Map every semantic group to one primary qualified slot or managed zone. Record section, mode,
anchor, ownership policy, and reason.
Physical section count does not determine group count. Do not reject a multi-section template just
because it has more than one section; reject only when the needed slot or preservation proof is
not stable.

Order mutations to limit path drift:

1. Copy/open the template output, resolve profile anchors, and snapshot policy inventory.
2. Add rehearsed V3 anchor bookmarks if required.
3. Remove replaceable ranges from the end backwards.
4. Insert front matter/special components, then main groups, then exceptions.
5. Re-query sections, anchors, and affected elements after the structural batch.
6. Apply measured formatting/component batches.
7. Execute only policy-owned TOC/bookmark/media regeneration or removal after the body is final,
   save, and independently read back.

If two plausible slots would materially change meaning, stop for a user decision. If an anchor no
longer resolves, stop; old indices are invalid after structure changes. For detailed owned-action
execution, read [mutation-authority execution](mutation-authority-execution.md).
