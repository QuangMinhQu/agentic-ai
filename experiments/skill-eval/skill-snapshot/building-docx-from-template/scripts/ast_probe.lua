-- Emit a document containing one of every pandoc AST constructor, so the style
-- vocabulary is read off pandoc's own type system rather than guessed from
-- markdown syntax. Also reports any Block/Inline constructor the list misses.
local I = pandoc.Inlines
local s = function(t) return { pandoc.Str(t) } end

local blocks = {
  pandoc.Plain(s "plain"),
  pandoc.Para(s "para"),
  pandoc.LineBlock({ s "line one", s "line two" }),
  pandoc.CodeBlock("verbatim", pandoc.Attr("", {}, {})),
  pandoc.CodeBlock("x = 1", pandoc.Attr("", { "python" }, {})),
  pandoc.RawBlock("html", "<p>raw</p>"),
  pandoc.BlockQuote({ pandoc.Para(s "quote") }),
  pandoc.OrderedList({ { pandoc.Plain(s "one") } }),
  pandoc.BulletList({ { pandoc.Plain(s "bullet") } }),
  pandoc.DefinitionList({ { s "term", { { pandoc.Plain(s "def") } } } }),
  pandoc.HorizontalRule(),
  pandoc.Div({ pandoc.Para(s "div") }, pandoc.Attr("", {}, { ["custom-style"] = "ZProbe" })),
}
for lvl = 1, 9 do
  blocks[#blocks + 1] = pandoc.Header(lvl, s("h" .. lvl))
end
blocks[#blocks + 1] = pandoc.Figure(
  { pandoc.Plain({ pandoc.Image(s "alt", "nonexistent.png") }) },
  { long = s "figure caption" }, pandoc.Attr("", {}, {}))

-- SimpleTable -> Table keeps this readable; from_simple_table builds the
-- full Table AST node (head/bodies/foot) that the docx writer consumes.
blocks[#blocks + 1] = pandoc.utils.from_simple_table(pandoc.SimpleTable(
  s "table caption",
  { pandoc.AlignDefault, pandoc.AlignDefault },
  { 0, 0 },
  { s "h1", s "h2" },
  { { { pandoc.Plain(s "a") }, { pandoc.Plain(s "b") } } }))

local inlines = {
  pandoc.Str "str", pandoc.Space(), pandoc.Emph(s "emph"), pandoc.Underline(s "u"),
  pandoc.Strong(s "strong"), pandoc.Strikeout(s "strike"), pandoc.Superscript(s "sup"),
  pandoc.Subscript(s "sub"), pandoc.SmallCaps(s "sc"),
  pandoc.Quoted(pandoc.DoubleQuote, s "q"), pandoc.Code("code", pandoc.Attr()),
  pandoc.SoftBreak(), pandoc.LineBreak(),
  pandoc.Math(pandoc.InlineMath, "x^2"), pandoc.Math(pandoc.DisplayMath, "y=mc^2"),
  pandoc.RawInline("html", "<b>r</b>"),
  pandoc.Link(s "link", "https://x.y"), pandoc.Image(s "img", "nonexistent.png"),
  pandoc.Note({ pandoc.Para(s "note body") }),
  pandoc.Span(s "span", pandoc.Attr("", {}, { ["custom-style"] = "ZProbeInline" })),
  pandoc.Cite(s "cite", { pandoc.Citation("k", pandoc.NormalCitation) }),
}
blocks[#blocks + 1] = pandoc.Para(I(inlines))

-- Self-audit: anything in pandoc's constructor namespace we did not exercise.
local covered = {}
for _, b in ipairs(blocks) do covered[b.t] = true end
for _, i in ipairs(inlines) do covered[i.t] = true end
local BLOCK = { "Plain","Para","LineBlock","CodeBlock","RawBlock","BlockQuote",
  "OrderedList","BulletList","DefinitionList","Header","HorizontalRule","Table",
  "Figure","Div" }
local INLINE = { "Str","Emph","Underline","Strong","Strikeout","Superscript",
  "Subscript","SmallCaps","Quoted","Cite","Code","Space","SoftBreak","LineBreak",
  "Math","RawInline","Link","Image","Note","Span" }
for _, t in ipairs(BLOCK) do
  if not covered[t] then io.stderr:write("PROBE-UNCOVERED Block " .. t .. "\n") end
end
for _, t in ipairs(INLINE) do
  if not covered[t] then io.stderr:write("PROBE-UNCOVERED Inline " .. t .. "\n") end
end

function Pandoc(_)
  return pandoc.Pandoc(blocks, pandoc.Meta({
    title = I(s "T"), subtitle = I(s "S"),
    author = { I(s "A") }, date = I(s "D"),
    abstract = { pandoc.Para(s "Ab") },
  }))
end
