# Slot and anchor design

Choose anchors in this order:

1. a uniquely named existing bookmark;
2. a stable `paraId` returned by OfficeCLI;
3. a unique, verified role/text signature;
4. a V3-namespaced bookmark added on a rehearsal copy;
5. an index only within one batch with no prior structural mutation.

Record both boundaries, the section membership, surrounding preserved elements, and why the
anchor is unique. Resolve anchors again on the output copy before removal/insertion. Remove a
replaceable range from the end backwards. After any structural batch, query again before using
new paths. A duplicate or vanished signature is a stop condition, never an invitation to choose
the first match.

`replace` removes only the established editable region. `append-before`/`append-after` preserves
both anchors. `fill-placeholder` is valid only if replacing the placeholder has been rehearsed.

For `hybrid-scaffold` or `managed-manuscript`, a managed zone is a larger slot with the same
anchor requirements. Record its ownership separately from its neighbouring preserved structures,
then verify every policy-owned field, bookmark, caption, table, and media action. A body boundary
may not cross a section carrier unless the policy explicitly preserves that carrier and rehearsal
proves the operation leaves it intact.
