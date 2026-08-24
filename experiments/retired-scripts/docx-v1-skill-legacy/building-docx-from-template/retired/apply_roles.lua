-- RETIRED 2026-08-10. NOT part of the pipeline: nothing runs this file.
-- It is kept as the REFERENCE IMPLEMENTATION that `scripts/build_docx.py` was ported from
-- and cites by name (`section_of`, the role-major claim loop). The port silently dropped
-- `section` and `after`, and this file is how that was diagnosed -- so it earns its place
-- as evidence, not as code. Do not add features here; add them to build_docx.py.
-- Apply a template role map to the document, so content markdown stays clean.
--
-- The bridge between `analyzing-docx-template` and `building-docx-from-template`.
-- The analysis skill measures which paragraph roles a template carries in DIRECT
-- formatting, synthesizes a named style for each, and writes them to
-- template.map.json. This filter is what makes those names reachable: it wraps the
-- matching blocks in `Div {custom-style="…"}` at build time, which is the only
-- mechanism pandoc's docx writer offers for a style name outside its own vocabulary.
--
-- Why a map instead of annotating the markdown: the content must stay portable. The
-- same chapter should build against a different template by swapping the map, and an
-- author should never have to paste `::: {custom-style="Tpl Affiliation"}` by hand.
--
-- Input:  ROLE_MAP env var -> path to template.map.json
-- Output: same document, matched blocks wrapped (and reported on stderr)
--
-- Map format (every field optional except id/style/match):
--   { "roles": [
--       { "id": "title", "style": "Tpl Title", "as": "para",
--         "match": { "block": "Header", "level": 1, "index": 1 } },
--       { "id": "affiliation", "style": "Tpl Affiliation",
--         "match": { "block": "Para", "pattern": "^<sup>%d+</sup>" } },
--       { "id": "reference", "style": "Tpl Reference",
--         "match": { "block": "Para", "section": "^References$" } }
--   ] }
--
-- match keys:
--   block    "Header" | "Para" | "BlockQuote" | "CodeBlock" | "Table" | "*"
--   level    header level (Header only)
--   index    N -> only the Nth block that otherwise matches; omit for all
--   pattern  Lua pattern tested against the block's plain text
--   section  Lua pattern; restrict to blocks under the header matching it, up to
--            the next header of the same or higher level
--   after    role id; only match blocks that come after that role's last match
-- as:
--   "div"  (default) wrap in place, keeping the block type
--   "para" replace a Header with a styled paragraph -- use this for a chapter title
--          that must NOT become a numbered heading

local map_path = os.getenv("ROLE_MAP")
local roles = {}

if map_path and map_path ~= "" then
  local fh = io.open(map_path, "r")
  if fh then
    local ok, decoded = pcall(pandoc.json.decode, fh:read("a"))
    fh:close()
    if ok and decoded and decoded.roles then roles = decoded.roles end
  end
end

local function text_of(block)
  return pandoc.utils.stringify(block)
end

-- Section index: for every block, which top-level header governs it.
local function section_of(blocks)
  local owner, current, current_level = {}, nil, 99
  for i, b in ipairs(blocks) do
    if b.t == "Header" then
      if b.level <= current_level or current == nil then
        current, current_level = text_of(b), b.level
      end
    end
    owner[i] = current
  end
  return owner
end

local function matches(block, m, section)
  local want = m.block or "*"
  if want ~= "*" and block.t ~= want then return false end
  if m.level and (block.t ~= "Header" or block.level ~= m.level) then return false end
  if m.pattern and not string.find(text_of(block), m.pattern) then return false end
  if m.section then
    if not section then return false end
    if not string.find(section, m.section) then return false end
    -- the section header itself is not part of its own body
    if block.t == "Header" then return false end
  end
  return true
end

function Pandoc(doc)
  if #roles == 0 then return doc end

  local blocks = doc.blocks
  local section = section_of(blocks)
  local last_index_of = {}   -- role id -> last block index it claimed
  local applied = {}

  for _, role in ipairs(roles) do
    local m = role.match or {}
    local seen = 0
    local floor = 0
    if m.after and last_index_of[m.after] then floor = last_index_of[m.after] end

    for i = floor + 1, #blocks do
      local b = blocks[i]
      -- never re-wrap a block another role already claimed
      if b.t ~= "Div" or not (b.attributes and b.attributes["custom-style"]) then
        if matches(b, m, section[i]) then
          seen = seen + 1
          if (not m.index) or m.index == seen then
            local inner
            if role.as == "para" and b.t == "Header" then
              inner = { pandoc.Para(b.content) }
            else
              inner = { b }
            end
            blocks[i] = pandoc.Div(inner, pandoc.Attr("", {}, { ["custom-style"] = role.style }))
            last_index_of[role.id] = i
            applied[role.id] = (applied[role.id] or 0) + 1
            -- One line per CLAIM, not just a total. A count cannot distinguish "matched the
            -- blocks it was written for" from "swallowed the document"; the claim record can,
            -- and every check that reads it is then a predicate over data already measured.
            -- clip on a CHARACTER boundary: :sub() counts bytes and would cut a
            -- multi-byte character in half, which makes the record undecodable
            local t = pandoc.utils.stringify(b):gsub("%s+", " ")
            local cut = utf8.offset(t, 61)
            io.stderr:write(string.format("CLAIM %s %d %s %s\n", role.id, i, b.t,
              cut and t:sub(1, cut - 1) or t))
            if m.index then break end
          end
        end
      end
    end
  end

  -- Report on stderr so the build script can gate on it: a role that matched
  -- nothing means the map is stale for this content, which is a silent
  -- formatting loss exactly like the one the map exists to prevent.
  -- `"required": false` marks a role that legitimately may not occur in every
  -- content file (a References section, an appendix). Default is required, so a
  -- silent formatting loss is a REJECT unless the contract author says otherwise.
  io.stderr:write(string.format("BLOCKS %d\n", #blocks))
  for _, role in ipairs(roles) do
    local n = applied[role.id] or 0
    local flag = ""
    if n == 0 and role.required == false then flag = " (optional)" end
    io.stderr:write(string.format("ROLE %s -> %s : %d block(s)%s\n",
      role.id, role.style, n, flag))
  end

  doc.blocks = blocks
  return doc
end
