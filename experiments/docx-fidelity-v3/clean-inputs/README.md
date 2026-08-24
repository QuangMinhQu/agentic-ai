# Clean V3 blind-test inputs

These two self-contained input pairs are sanitized copies for V3 evaluation.
The original templates and source Markdown are not test workspaces and must not
be mutated. Each pair keeps only native Markdown components that have a visible
counterpart in its template: headings, prose, native lists, and tables.

| Pair | Template source | Content source | Deliberate removals |
| --- | --- | --- | --- |
| `style-eseps` | `experiments/templates/style_format_template.docx` | `experiments/content/style_noidung.compat.md` | Four unbacked figure placeholders |
| `test-computer-vision` | `experiments/templates/test_format_template.docx` | `experiments/content/test_noidung.md` | One unbacked figure placeholder and all display/inline mathematical notation |

The `.docx` and `content.md` files inside each directory are the only allowed
input files for a blind evaluator. Treat them as immutable; write all work,
renders, logs, reports, and any delivery document outside this directory.

The retained Markdown tables are intentional: both templates contain native
table structure. No image asset, figure placeholder, equation, code block, or
blockquote remains in either content file.
