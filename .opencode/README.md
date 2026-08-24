# OpenCode DOCX Fidelity V3 setup

OpenCode is intentionally restricted to the V3 DOCX skill pair. The canonical source lives in
`.claude/skills/`; `.opencode/skills/` contains symlinks to those exact directories, so there is
one source of truth and no copy step after a V3 skill update.

| OpenCode skill | Canonical source |
|---|---|
| `analyzing-docx-template` | `.claude/skills/analyzing-docx-template/` |
| `building-docx-from-template` | `.claude/skills/building-docx-from-template/` |

`opencode.json` and `agent/docx.md` deliberately whitelist only these two names. Keep wildcard
deny **before** the two explicit allows: OpenCode evaluates the later specific rules as overrides.
This prevents unrelated `.claude`, global OpenCode, and OfficeCLI-bundled skills from entering the
DOCX operator's skill tool.

## V3 contract

The operator follows the V3 Markdown-and-OfficeCLI workflow:

1. profile a template into Markdown evidence and a rehearsed template profile;
2. require policy authority for hybrid or managed-manuscript work;
3. write content/build plans before mutation;
4. mutate only a copy with OfficeCLI, then independently read it back;
5. record scoped visual/format deltas and complete the bounded repair loop;
6. render and review the result before claiming `QA VERIFIED`.

V2 scripts, Pandoc DOCX writing, Python/OOXML manipulation, LibreOffice, and Word automation are
not part of the OpenCode default path. V2 may be used only as separately-labelled formal comparison
evidence outside these two skills.

## Verify discovery and configuration

Run from the repository root after changing OpenCode config or the symlinks:

```bash
readlink -f .opencode/skills/analyzing-docx-template
readlink -f .opencode/skills/building-docx-from-template
opencode debug agent docx
opencode run --agent docx "Do not mutate files. List the exact skills available through your skill tool."
```

The resolved target paths must be the two `.claude/skills/...` directories, and the live agent must
list exactly `analyzing-docx-template` and `building-docx-from-template`.

## Visual validation environment

OfficeCLI screenshot uses Playwright Chromium. Chromium can be installed correctly while an
agent's sandbox still prevents its child browser process from launching, which OfficeCLI reports as
`no_screenshot_backend`. In that case a host visual-review runner must execute the same screenshot
command with browser permission. It is an environment blocker, not proof that the template or
output is unsupported. Preserve the contact-sheet path, exact error, QA report, and delta ledger
for that handoff.
