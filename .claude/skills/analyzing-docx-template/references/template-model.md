# Template model

## Physical section

A Word section is a layout region carried by `sectPr`/a section-break paragraph. Profile its index,
carrier/break type, geometry, columns, page numbering, header/footer references, and a cautious
semantic interpretation such as `cover`, `main`, or `appendix-landscape`. Never infer it from
heading depth.

## Semantic slot

A slot is an editable, bounded region in a physical section. It has semantic ID, start/end anchor,
mode (`replace`, `append-before`, `append-after`, `fill-placeholder`), supported component kinds,
default/exception exemplars, preserved neighbours, and rehearsal result. One section may contain
several slots; a group may span more than one section only when each placement is explicit.

## Mutation authority

The authority declares whether the template is `strict-slot`, `hybrid-scaffold`, or
`managed-manuscript`. It assigns every surface to either `preserved` or `managed` ownership and
states the permitted post-build action. It is defined in
[the mutation-authority reference](mutation-authority.md), not inferred from the existence of
old manuscript content.

## Preserved region

Default-preserve header/footer, section carriers, fields/TOC, bookmarks, numbering, theme, media,
cover ornament, legal text, form/signature regions, and any unclassified content outside a slot.
Every preserved region needs an anchor and a post-build check. A managed region needs the same
proof plus a stated replacement/regeneration/removal outcome.

## Exemplar

An exemplar is a real element selected by semantic role. Use a clone recipe only when its children
are clone-safe; otherwise measure its typed properties from independent readback. A style name is
supporting evidence, never enough by itself.

## Support result

`SUPPORTED` needs a slot, exemplar, writer/readback path, and rehearsal. `SUPPORTED WITH REVIEW`
needs a specific visual/semantic exception review. `UNSUPPORTED` means one of these is absent.
