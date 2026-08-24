-- RETIRED 2026-08-10. NOT part of the pipeline: nothing runs this file.
-- Superseded by `RAW_TOGGLE` in `scripts/build_docx.py`, which handles the same raw-HTML
-- `<sup>`/`<sub>` markup on the officecli writer. Kept because it records the measurement
-- that made the behaviour necessary in the first place -- pandoc's docx writer drops raw
-- `<sup>` silently, flattening affiliation markers. Removing the pandoc writer removed this
-- filter with it, and 13 superscripts vanished before anything replaced it.
-- Rescue <sup>/<sub> written as raw HTML in the markdown.
--
-- pandoc's markdown reader keeps `<sup>1</sup>` as RawInline (Format "html").
-- The docx writer has no handler for raw html, so it drops the tags and keeps
-- the digit at baseline: author affiliation markers silently flatten from
-- "Lan^1" to "Lan1". Measured on pandoc 3.8. This filter turns the raw tags
-- back into real Superscript / Subscript nodes, which the docx writer does
-- render (w:vertAlign).
--
-- Native pandoc syntax (^1^ / ~1~) is unaffected and still preferred in source.

local OPEN = { ["<sup>"] = "sup", ["<sub>"] = "sub" }
local CLOSE = { ["</sup>"] = "sup", ["</sub>"] = "sub" }

local function tag_of(el)
  if el.t ~= "RawInline" then return nil end
  local fmt = tostring(el.format):lower()
  if fmt ~= "html" and fmt ~= "html4" and fmt ~= "html5" then return nil end
  return el.text:lower():gsub("%s+", "")
end

function Inlines(inlines)
  local out, buf, mode = {}, nil, nil
  for _, el in ipairs(inlines) do
    local tag = tag_of(el)
    if tag and OPEN[tag] and not buf then
      buf, mode = {}, OPEN[tag]
    elseif tag and CLOSE[tag] and buf and CLOSE[tag] == mode then
      out[#out + 1] = (mode == "sup") and pandoc.Superscript(buf) or pandoc.Subscript(buf)
      buf, mode = nil, nil
    elseif buf then
      buf[#buf + 1] = el
    else
      out[#out + 1] = el
    end
  end
  -- Unbalanced open tag: keep the text rather than swallowing it.
  if buf then
    for _, e in ipairs(buf) do out[#out + 1] = e end
  end
  return out
end
