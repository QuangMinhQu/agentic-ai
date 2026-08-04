#!/usr/bin/env python3
"""lint_agents.py — check Claude Code agent definitions against the shipped contract.

Encodes the authoritative contract transcribed from code.claude.com/docs on 2026-07-30
(`sub-agents.md` frontmatter table, `tools-reference.md` inventory) and the defect classes
measured in research-reports/agents-industry-report.md (D7).

Usage:
    python3 experiments/lint_agents.py <dir-or-file> [more...]
    python3 experiments/lint_agents.py .claude/agents --json
    python3 experiments/lint_agents.py ~/.claude/agents --strict   # warnings fail too

Exit codes: 0 clean (or warnings only), 1 errors found, 2 bad invocation.
Requires: Python 3.9+, PyYAML.

Contract drift is expected. Re-check CONTRACT_DATE against the live docs before trusting
a clean run; the tool prints the date it was calibrated on.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

try:
    import yaml
except ImportError:
    sys.exit("lint_agents.py needs PyYAML:  pip install pyyaml")

CONTRACT_DATE = "2026-07-30"

# --- frontmatter contract: sub-agents.md "Supported frontmatter fields" -------------
REQUIRED_FIELDS = {"name", "description"}
OPTIONAL_FIELDS = {
    "tools", "disallowedTools", "model", "permissionMode", "maxTurns", "skills",
    "mcpServers", "hooks", "memory", "background", "effort", "isolation", "color",
    "initialPrompt",
}
OFFICIAL_FIELDS = REQUIRED_FIELDS | OPTIONAL_FIELDS
GOVERNANCE_FIELDS = {"permissionMode", "hooks", "mcpServers", "background"}

# fields that look right but belong to a different schema, so the harness ignores them
CONFUSABLE_FIELDS = {
    "allowedTools": "the slash-command field; agents use `tools`",
    "allowed-tools": "the slash-command field; agents use `tools`",
    "disallowed-tools": "use `disallowedTools` (camelCase)",
    "mcp-servers": "use `mcpServers` (camelCase)",
    "permission-mode": "use `permissionMode` (camelCase)",
    "max-turns": "use `maxTurns` (camelCase)",
    "system-prompt": "the body IS the system prompt",
    "prompt": "the body IS the system prompt (SDK-only field)",
    "category": "not in the agent spec; a third-party registry field",
    "emoji": "not in the agent spec; use `color`",
    "version": "not in the agent spec",
    "author": "not in the agent spec",
}

# --- tool inventory: tools-reference.md ---------------------------------------------
OFFICIAL_TOOLS = {
    "Agent", "Artifact", "AskUserQuestion", "Bash", "CronCreate", "CronDelete", "CronList",
    "Edit", "EndConversation", "EnterPlanMode", "EnterWorktree", "ExitPlanMode",
    "ExitWorktree", "Glob", "Grep", "LSP", "ListMcpResourcesTool", "Monitor",
    "NotebookEdit", "PowerShell", "PushNotification", "Read", "ReadMcpResourceTool",
    "RemoteTrigger", "ReportFindings", "ScheduleWakeup", "SendMessage", "SendUserFile",
    "ShareOnboardingGuide", "Skill", "TaskCreate", "TaskGet", "TaskList", "TaskOutput",
    "TaskStop", "TaskUpdate", "TodoWrite", "ToolSearch", "WaitForMcpServers", "WebFetch",
    "WebSearch", "Workflow", "Write",
}
TOOL_ALIASES = {"Task": "Agent"}                 # renamed in v2.1.63, alias still honoured
LEGACY_TOOLS = {"MultiEdit": "superseded by Edit; permissions rules for it are not consulted"}
# removed from EVERY subagent (filter 1)
ALWAYS_REMOVED = {
    "AskUserQuestion", "EndConversation", "EnterPlanMode", "ScheduleWakeup",
    "TaskOutput", "WaitForMcpServers", "Workflow",
}
# built-ins a BACKGROUND subagent keeps (filter 2). Background is the default since v2.1.198.
BACKGROUND_SURVIVORS = {
    "Read", "Grep", "Glob", "Bash", "PowerShell", "Edit", "Write", "NotebookEdit",
    "WebFetch", "WebSearch", "TodoWrite", "Skill", "ToolSearch", "EnterWorktree",
    "ExitWorktree", "Monitor", "TaskStop", "SendMessage", "Artifact",
}
# these follow filter 1's conditions wherever the subagent runs
BACKGROUND_EXEMPT = {"Agent", "ExitPlanMode"}

MODEL_ALIASES = {"sonnet", "opus", "haiku", "fable", "inherit"}
DATED_MODEL_RE = re.compile(r"^claude-[a-z0-9.\-]*-\d{8}$")
VALID_COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
VALID_PERMISSION_MODES = {"default", "acceptEdits", "auto", "dontAsk", "bypassPermissions",
                          "plan", "manual"}
VALID_MEMORY_SCOPES = {"user", "project", "local"}
VALID_EFFORT = {"low", "medium", "high", "xhigh", "max"}

FM_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.S)
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
TOOL_TOKEN_RE = re.compile(r"[A-Za-z_][\w:\-]*(?:\([^)]*\))?")

TRIGGER_RE = re.compile(r"\buse (this|when|for|proactively)|\bwhen\b|\bif\b|\btrigger\b|"
                        r"\binvoke\b|\bbefore\b|\bafter\b", re.I)
COORD_HEADING_RE = re.compile(
    r"^#{1,4}\s*.*(communication protocol|integration with other agents?|"
    r"coordination|working with other agents?|agent collaboration|handoff)", re.I | re.M)
ASK_USER_RE = re.compile(
    r"ask (the )?(user|human)|request clarification|clarifying question|"
    r"ask for (approval|confirmation|clarification)|confirm with (the )?user", re.I)
DELEGATION_MENTION_RE = re.compile(r"\bAgent tool\b|\bTask tool\b|\bspawn\b.*\bagent|"
                                   r"\bdelegate\b.*\bagent", re.I)
STALE_CONTEXT_RE = re.compile(
    r"\bas (discussed|mentioned) (above|earlier)\b|\bthe file we (were|are)\b|"
    r"\bearlier in (this|the) conversation\b|\bas we established\b", re.I)


class Finding:
    __slots__ = ("path", "level", "code", "msg")

    def __init__(self, path, level, code, msg):
        self.path, self.level, self.code, self.msg = path, level, code, msg

    def as_dict(self):
        return {"file": self.path, "level": self.level, "code": self.code, "message": self.msg}


def split_frontmatter(text):
    m = FM_RE.match(text)
    if not m:
        return None, text, None
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        first = str(e).splitlines()[0] if str(e) else "unparseable"
        return None, text[m.end():], first
    if not isinstance(fm, dict):
        return None, text[m.end():], "frontmatter is not a mapping"
    return fm, text[m.end():], None


def tool_tokens(value):
    """Normalise a tools/disallowedTools value into bare tool names."""
    if value is None:
        return None
    if isinstance(value, str):
        raw = TOOL_TOKEN_RE.findall(value)
    elif isinstance(value, list):
        raw = []
        for item in value:
            raw.extend(TOOL_TOKEN_RE.findall(str(item)))
    elif isinstance(value, dict):
        raw = [str(k) for k in value]
    else:
        raw = [str(value)]
    return [t.split("(")[0] for t in raw if t]


def lint_file(path):
    out = []

    def err(code, msg):
        out.append(Finding(path, "error", code, msg))

    def warn(code, msg):
        out.append(Finding(path, "warn", code, msg))

    def info(code, msg):
        out.append(Finding(path, "info", code, msg))

    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError as e:
        err("E000-unreadable", str(e))
        return out

    fm, body, yaml_err = split_frontmatter(text)
    if fm is None:
        if yaml_err:
            err("E001-yaml-invalid",
                f"frontmatter is not valid YAML ({yaml_err}). Multi-line <example> blocks and "
                f"literal \\n in an unquoted description are the usual cause; use a quoted or "
                f"block scalar, or move examples into the body.")
        else:
            err("E002-no-frontmatter", "no YAML frontmatter found; not a valid agent file")
        return out

    keys = {str(k) for k in fm}

    # --- foreign-harness detection: don't judge a file by the wrong contract ---------
    foreign = []
    if str(fm.get("mode", "")).lower() in {"primary", "subagent", "all"}:
        foreign.append("`mode:` field")
    if isinstance(fm.get("tools"), dict):
        foreign.append("`tools:` as a map")
    if isinstance(fm.get("color"), str) and fm["color"].startswith("#"):
        foreign.append("hex `color:`")
    if isinstance(fm.get("permission"), dict):
        foreign.append("`permission:` map")
    if foreign:
        info("I001-foreign-harness",
             f"this looks like an opencode-style agent file ({', '.join(foreign)}). "
             f"The Claude Code contract does not apply; skipping the rest of the checks.")
        return out

    # --- required / unknown fields --------------------------------------------------
    for f in sorted(REQUIRED_FIELDS - keys):
        err("E010-missing-required", f"missing required field `{f}`")
    for k in sorted(keys - OFFICIAL_FIELDS):
        hint = CONFUSABLE_FIELDS.get(k)
        if hint:
            err("E011-wrong-field-name", f"`{k}` is not read by the harness: {hint}")
        else:
            warn("W011-unknown-field", f"`{k}` is not in the agent frontmatter spec; ignored")

    # --- name ------------------------------------------------------------------------
    name = fm.get("name")
    if isinstance(name, str):
        if ":" in name:
            err("E020-name-colon",
                "`name` cannot contain `:` (reserved for plugin-scoped ids); the file will "
                "not load")
        elif not NAME_RE.match(name):
            warn("W020-name-format",
                 f"`name: {name}` is not lowercase-and-hyphens; the spec says lowercase "
                 f"letters and hyphens")
    elif name is not None:
        err("E021-name-type", "`name` must be a string")

    # --- description ------------------------------------------------------------------
    desc = fm.get("description")
    if isinstance(desc, str):
        if len(desc.strip()) < 15:
            warn("W030-description-thin",
                 f"description is {len(desc.strip())} chars; it is the router's only input")
        if not TRIGGER_RE.search(desc):
            warn("W031-description-no-trigger",
                 "description states a role but no trigger condition; say WHEN to delegate "
                 "(81.5% of the measured corpus has this defect)")
        if len(desc) > 800:
            warn("W032-description-bloat",
                 f"description is {len(desc)} chars and is always resident in context; "
                 f"move detail into the body")
        if "<example>" in desc or "\\n" in desc:
            warn("W033-description-example-blocks",
                 "<example> blocks / literal \\n in the description are the documented cause "
                 "of unparseable frontmatter; put examples in the body")
    elif desc is not None:
        err("E031-description-type", "`description` must be a string")

    # --- tools --------------------------------------------------------------------------
    tools = tool_tokens(fm.get("tools"))
    disallowed = tool_tokens(fm.get("disallowedTools"))
    granted = set()
    if tools is None:
        info("I040-tools-omitted",
             "no `tools` field: inherits every tool available to subagents "
             "(43.4% of the measured corpus does this)")
    else:
        if not tools:
            err("E040-tools-empty", "`tools` is present but resolves to nothing")
        for t in tools:
            if t.startswith("mcp__"):
                granted.add(t)
                continue
            base = TOOL_ALIASES.get(t, t)
            if base in LEGACY_TOOLS:
                warn("W041-legacy-tool", f"`{t}` is legacy: {LEGACY_TOOLS[base]}")
                granted.add(base)
            elif base not in OFFICIAL_TOOLS:
                err("E041-unknown-tool",
                    f"`{t}` is not in the current tool inventory; a partially-stale list is "
                    f"silently narrowed, so the agent launches weaker than intended")
            else:
                if t in TOOL_ALIASES:
                    info("I041-tool-alias", f"`{t}` was renamed to `{base}` in v2.1.63")
                granted.add(base)
        if granted and all(t in ALWAYS_REMOVED for t in granted if not t.startswith("mcp__")):
            err("E042-all-tools-filtered",
                "every listed tool is removed from all subagents; the agent will fail to launch")
        for t in sorted(granted):
            if t in ALWAYS_REMOVED:
                err("E043-tool-always-removed",
                    f"`{t}` is removed from every subagent regardless of this list")
            elif t not in BACKGROUND_SURVIVORS and t not in BACKGROUND_EXEMPT \
                    and not t.startswith("mcp__"):
                warn("W043-tool-stripped-in-background",
                     f"`{t}` is stripped when this subagent runs in the background, which is "
                     f"the default; set `background: false`-style foreground use deliberately "
                     f"or drop the tool")

    if disallowed is not None and tools is not None:
        both = (set(tools) & set(disallowed))
        if both:
            warn("W044-tool-in-both-lists",
                 f"{', '.join(sorted(both))} appear in both `tools` and `disallowedTools`; "
                 f"disallowedTools is applied first, so they are removed")

    # --- governance ---------------------------------------------------------------------
    if not (keys & GOVERNANCE_FIELDS):
        warn("W050-no-governance",
             "no permissionMode / hooks / mcpServers / background field. These four are used "
             "by 0.0% of the measured corpus and are the whole governance surface")

    pm = fm.get("permissionMode")
    if pm is not None:
        if str(pm) not in VALID_PERMISSION_MODES:
            err("E051-bad-permission-mode",
                f"`permissionMode: {pm}` is not one of {sorted(VALID_PERMISSION_MODES)}")
        elif str(pm) == "bypassPermissions":
            warn("W051-bypass-permissions",
                 "`bypassPermissions` lets this agent write to .git, .claude, .vscode and "
                 "similar without approval")

    mem = fm.get("memory")
    if mem is not None and str(mem) not in VALID_MEMORY_SCOPES:
        err("E052-bad-memory-scope",
            f"`memory: {mem}` must be one of {sorted(VALID_MEMORY_SCOPES)}")

    eff = fm.get("effort")
    if eff is not None and str(eff) not in VALID_EFFORT:
        err("E053-bad-effort", f"`effort: {eff}` must be one of {sorted(VALID_EFFORT)}")

    iso = fm.get("isolation")
    if iso is not None and str(iso) != "worktree":
        err("E054-bad-isolation", f"`isolation: {iso}` — the only documented value is `worktree`")

    col = fm.get("color")
    if col is not None and str(col) not in VALID_COLORS:
        warn("W055-bad-color",
             f"`color: {col}` is not one of {sorted(VALID_COLORS)}; hex values are an "
             f"opencode convention, not a Claude Code one")

    mt = fm.get("maxTurns")
    if mt is not None and not isinstance(mt, int):
        err("E056-bad-maxturns", "`maxTurns` must be an integer")

    # --- model --------------------------------------------------------------------------
    model = fm.get("model")
    if model is None:
        info("I060-model-omitted", "no `model`: defaults to `inherit`")
    else:
        ms = str(model)
        if DATED_MODEL_RE.match(ms):
            err("E060-dated-model-pin",
                f"`model: {ms}` pins a dated model ID. 6.5% of the measured corpus still pins "
                f"a May-2025 ID. Use an alias ({', '.join(sorted(MODEL_ALIASES))}) or a "
                f"non-dated ID")
        elif ms not in MODEL_ALIASES and not ms.startswith("claude-"):
            warn("W060-unrecognised-model",
                 f"`model: {ms}` is neither an alias nor a claude-* ID; if it resolves outside "
                 f"your availableModels allowlist it is skipped and the agent runs inherited")

    # --- body ---------------------------------------------------------------------------
    body_stripped = body.strip()
    lines = body_stripped.count("\n") + 1 if body_stripped else 0
    if lines == 0:
        err("E070-empty-body", "no body: the body is the system prompt")
    elif lines < 8:
        warn("W070-body-thin", f"body is {lines} lines; likely under-specified")
    elif lines > 400:
        warn("W071-body-long",
             f"body is {lines} lines (corpus median 154, p75 281). A specialist that long is "
             f"usually a primary-agent prompt in the wrong slot")

    if COORD_HEADING_RE.search(body):
        can_delegate = "Agent" in granted or (tools is None) or bool(
            DELEGATION_MENTION_RE.search(body))
        if not can_delegate:
            err("E080-coordination-without-mechanism",
                "the body has an inter-agent coordination section but the agent cannot "
                "delegate or message peers. 22.9% of the corpus does this; 98.6% of those "
                "have no mechanism. Grant `Agent`/`SendMessage` or delete the section")
        elif tools is not None and "SendMessage" not in granted and "Agent" not in granted:
            warn("W080-coordination-weak",
                 "coordination section present but neither `Agent` nor `SendMessage` is granted")

    if ASK_USER_RE.search(body):
        if pm is None or str(pm) != "plan":
            warn("W081-asks-user",
                 "the body tells the agent to ask the user something, but `AskUserQuestion` is "
                 "removed from every subagent. If this is a gate, implement it with a "
                 "`PreToolUse` hook; if this file runs as a main session, say so in the body")

    if STALE_CONTEXT_RE.search(body):
        err("E082-assumes-parent-context",
            "the body refers to prior conversation. A subagent receives only the delegation "
            "prompt string; no history crosses the boundary")

    if not re.search(r"^\s*(runs as|execution context)\s*:", body, re.I | re.M):
        info("I090-no-execution-contract",
             "body does not declare which execution contract it targets (subagent / main "
             "session via --agent / team teammate). The three differ in tool filters, "
             "prompt composition and whether skills/mcpServers apply")

    return out


# directory names that hold a different artefact kind; skipped when walking a tree.
# Point the linter straight at one of these if you really want it linted.
SKIP_SUBTREES = {
    "node_modules", "commands", "skills", "hooks", "docs", "doc", "workflows",
    "instructions", "chatmodes", "prompts", "rules", "templates", "examples",
    "test", "tests", "website", "web-ui", "assets", "images", "dist", "build",
}

# markdown files that live alongside agents but are never agent definitions
NOT_AGENT_FILES = {
    "README.MD", "SKILL.MD", "AGENTS.MD", "CLAUDE.MD", "GEMINI.MD", "ARCHITECTURE.MD",
    "CONTRIBUTING.MD", "CHANGELOG.MD", "LICENSE.MD", "INDEX.MD", "SECURITY.MD",
    "SUPPORT.MD", "CODE_OF_CONDUCT.MD", "MEMORY.MD", "TODO.MD", "NOTES.MD",
}


def collect(paths):
    files = []
    for p in paths:
        if os.path.isfile(p):
            if os.path.basename(p).upper() in NOT_AGENT_FILES:
                continue
            files.append(p)
        elif os.path.isdir(p):
            for dirpath, dirnames, filenames in os.walk(p):
                dirnames[:] = [d for d in dirnames
                               if d not in SKIP_SUBTREES and not d.startswith(".")]
                for fn in sorted(filenames):
                    if fn.endswith(".md") and fn.upper() not in NOT_AGENT_FILES:
                        files.append(os.path.join(dirpath, fn))
        else:
            print(f"lint_agents: no such path: {p}", file=sys.stderr)
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=f"Lint Claude Code agent definitions (contract as of {CONTRACT_DATE}).")
    ap.add_argument("paths", nargs="+", help="agent .md files or directories")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--strict", action="store_true", help="warnings also fail the run")
    ap.add_argument("--quiet", action="store_true", help="hide info-level notes")
    args = ap.parse_args(argv)

    files = collect(args.paths)
    if not files:
        print("lint_agents: no agent files found", file=sys.stderr)
        return 2

    findings = []
    for f in files:
        findings.extend(lint_file(f))
    if args.quiet:
        findings = [f for f in findings if f.level != "info"]

    errors = sum(1 for f in findings if f.level == "error")
    warns = sum(1 for f in findings if f.level == "warn")

    if args.json:
        print(json.dumps({
            "contract_date": CONTRACT_DATE,
            "files": len(files),
            "errors": errors, "warnings": warns,
            "findings": [f.as_dict() for f in findings],
        }, indent=2))
    else:
        by_file = {}
        for f in findings:
            by_file.setdefault(f.path, []).append(f)
        icon = {"error": "ERROR", "warn": " WARN", "info": " note"}
        for path in sorted(by_file):
            print(f"\n{path}")
            for f in sorted(by_file[path], key=lambda x: ("error", "warn", "info").index(x.level)):
                print(f"  {icon[f.level]}  {f.code}")
                for i, line in enumerate(_wrap(f.msg, 92)):
                    print(f"          {line}")
        clean = len(files) - len(by_file)
        print(f"\n{'-'*72}")
        print(f"contract calibrated {CONTRACT_DATE} — re-verify against the live docs")
        print(f"{len(files)} file(s): {errors} error(s), {warns} warning(s), "
              f"{clean} with no findings")

    if errors or (args.strict and warns):
        return 1
    return 0


def _wrap(s, width):
    words, line, out = s.split(), "", []
    for w in words:
        if len(line) + len(w) + 1 > width:
            out.append(line); line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        out.append(line)
    return out or [""]


if __name__ == "__main__":
    sys.exit(main())
