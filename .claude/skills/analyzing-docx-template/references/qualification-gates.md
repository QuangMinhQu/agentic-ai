# Qualification gates

Qualification is per template identity, OfficeCLI version, slot, component list, recipe, and
render path. Rehearsal tests the actual production operation on a disposable template copy.

1. Resolve slot/managed-zone boundaries, policy ownership, and preserve-region anchors on the copy.
2. Insert sentinels covering short/long text, claimed heading levels, inline variation, and each
   special component. A body slot must overflow a page; `Hello world` is insufficient.
3. Exercise the planned clone or typed recipe and the intended remove/replace/regenerate operation.
4. Run `officecli validate`, then independently query sections, fields, bookmarks, and formatting.
5. Render and inspect every page when small, otherwise a contact sheet plus full-size
   representative pages, every section transition, and a specimen for every output role.
6. Discard the rehearsal copy. Record the evidence and qualify only the passing slots/components.

Reject on schema/critical issue, changed section geometry/header-footer references, changed
preserved inventory, policy-owned post-state mismatch, missing anchors, unexpected blank pages,
or unaccepted visual output.
If a role differs visually but its target scope and typed recipe are safe, record `REPAIRABLE`
with a role delta rather than refusing before a builder can repair it. If the renderer is
unavailable, record `VISUAL BACKEND BLOCKED`; it is an environment handoff, never visual PASS.
`PROFILED` is not a build authorization.
