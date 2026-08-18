# The two DOCX skills — architecture, and an audit of what is hardcoded

*Written 2026-08-17 from the installed files. Every "hardcoded / not hardcoded" verdict below
was checked against the code, and the ones that changed that day were changed because the
audit found them, not because they looked wrong.*

---

## 1. The shape

Two skills. The first **measures a template and produces a plan**; the second **executes the
plan and verifies the result**. They meet at three files and nothing else.

```
        ANALYSIS                                    BUILD
   ───────────────────                        ──────────────────
   template.docx                              content.md + template.docx
        │                                              │
   survey.py  ── vocabulary.py                         │
        │      ── verdict.py                           │
        │      ── cluster.py                           │
        ▼                                              │
   <template>.evidence/   ledger                       │
        │                                              │
   pick.json     ◀── the ONLY hand-written file        │
        │                                              │
   compile_map.py ──runs build_docx.py --roles-only    │
        │                                              │
        ├──▶ <template>.map.json ──────────────────────▶│  the contract between them
        │                                              ▼
   make_contract.py                             build_docx.py
        └──▶ <template>.contract.md             pandoc READS · officecli WRITES
                                                       │
                                                       ▼
                                                  gates.py  ── 21 gates
                                                       └──▶ out.docx + contact sheet
```

**The division of labour is one sentence, and every script obeys it:**
scripts measure · the agent names · gates verify.

### Why two skills and not one

The template is analysed **once** and built against **many times**. The map is a durable
artifact with a lifetime of its own — it is stamped, versioned by the compiler's own sha, and
checked on every build. Merging the skills would re-derive the plan on each run and lose the
one thing that makes the plan auditable.

### What each layer is allowed to decide

| layer | decides | cannot decide |
|---|---|---|
| `survey.py` + friends | what the template **contains** | what any of it **means** |
| `pick.json` (the agent) | which cluster is which **role**, and what its selector keys on | any number — geometry is copied, never typed |
| `compile_map.py` | whether the pick is **expressible and consistent** | whether a role is the *right* role |
| `build_docx.py` | how to write the plan into OOXML | anything about the plan |
| `gates.py` | whether the result matches the plan **and the template** | how to fix a failure |

---

## 2. Is it "the agent discovers", or did we pave the road?

Both, deliberately, and the split is the design:

- **Measurement is paved** — and must be. When the truthfulness verdict was an enum a model
  picked from, three models gave three different answers on one template. It is a count now.
- **Judgement is free.** Nothing tells the agent which cluster is the title. `pick.json` is
  the only hand-written file in either skill, and it is exactly the editorial step.

The failure this framing exposed, and what changed because of it: **for a long time the agent
was asked to judge and then denied the observation that would let it check itself.** The
dry-run reported `template=1 Para:1 content=1 Para:1` — counts and types, no text. A map whose
`title` role styled the first author line as the paper's title read exactly like a correct one
and passed every gate.

Four changes turned that around, and none of them makes the judgement for the agent:

| change | what it gives the agent |
|---|---|
| the dry-run prints the **claimed text** per corpus | sees `title → "Trần Hoàng Long: 11247401@…"` and fixes it unaided |
| `### Coverage` in the contract | `measures 1 of 21 clusters` — the number a summary omits |
| `selects_own_cluster` | names the roles the template corpus **cannot** validate |
| `shared style drift`, `restyle` | shows the loss, and provides the instrument to repair it |

The evidence that this is discovery and not paving: on the newest version, **Sonnet found
`restyle` on its own** from a reference file and a WARN line, and applied it to four styles —
one more than the hand-curated fixture had.

---

## 3. Hardcoding audit

The question is not "is there a constant" but **"if the world changes, does this constant
become a silent lie?"** A closed list that only catches what someone already saw is the
failure mode; a constant that mirrors a fixed external spec is not.

### 3a. Measured at runtime — nothing to go stale

| what | how it is obtained |
|---|---|
| the cluster feature set | every paragraph property `officecli help docx paragraph` lists, in schema order |
| which run properties are worth measuring | run schema ∩ style schema — both from officecli |
| the role-style property vocabulary | **probed**: a scratch style, one `set` per property, keep what sticks |
| the legal font set | the template's own usage |
| truthfulness, per style | counted from the template's own paragraphs |
| what a style should be restyled *to* | the majority value of its own paragraphs |
| the template's default style | read from `w:default="1"`, not assumed to be `Normal` |
| styleId ↔ w:name | read from `styles.tsv`, both directions |

The probe exists because reading the documentation was measured to be wrong in **both**
directions: `hangingIndent` works and is undocumented; `indent` is documented nowhere and is
refused outright — it must be spelled `leftIndent`.

### 3b. Constants that mirror a fixed external spec — correct as constants

`LUA_POSITIVE` / `LUA_NEGATED` (Lua's class set) · `KNOWN_MATCH` (our own selector schema) ·
`STRUCTURAL = {Header, Table}` (pandoc block kinds whose type carries meaning) · `SCRUB`
(OOXML core properties) · `_UNITS`, `_ALIGN`, `_READBACK`, `RENAME`, `CLUSTER_ALIAS`, `PAIRED`
(measured officecli facts, each with the measurement in the comment).

These do not rot: Lua will not add a class, and `justify → both` is what officecli does.

### 3c. Genuine word lists — three found, three fixed on 2026-08-17

Each was a closed list that could only catch what its author had already seen.

**Caption placeholders** — was `Hình|Hinh|Bảng|Bang|Figure|Table|Fig\.?`. Two languages, silent
on every other. Now structural: *a paragraph whose entire text is one bracketed span*.
Measured across the three corpora it finds **more** (7 vs 5, 10 vs 1) while correctly skipping
all 18 reference entries, which open with `[` and then continue. No language is named.

**Literal LaTeX** — was 18 command names. It was missing at least 12 that the very corpus it
was written against uses: `\Delta \Omega \begin \cup \ell \end \geq \hat \int \log \phi \quad`.
Now any TeX control sequence: `\\[A-Za-z]{2,}` plus surviving `$`/`$$`. On the raw markdown it
matches 103 where the list matched 48; on correctly-built documents **both match zero**, so the
widening costs no false positive.

> It found a real defect within minutes of landing. `\tag{1}` and `\tag{2}` were leaking into
> the delivered equations as literal `\tag1`, `\tag2` — and the build's own WARN said those
> commands "were dropped", which the document contradicts. A false claim had been sitting
> beside a gate that could not see it. Both are fixed; the affected fixture now REJECTs, which
> is correct — the document really is defective.

**Placeholder tokens** — was `{{…}}|<TODO>|lorem|xxxx`. Now split honestly:
*shape* (`{{…}}`, ALL-CAPS tokens in angle or square brackets — catches `[TÊN ĐỀ TÀI]`, which
the old pattern could not see) and *vocabulary* (`lorem ipsum`, `x{4,}`), with the second half
**labelled in the docstring as closed and why it is kept**. Zero false positives on all three
corpora.

### 3d. Word lists deliberately kept — and why each is safe

| list | why it does not rot |
|---|---|
| `default-style-map.json` | designed as guesses with a fallback; a miss produces a WARN, never a wrong style. Adding a name needs no code edit. |
| `MONO_CANDIDATES` | only ever picks a font **the template already declares**; a miss means "no monospace font" → WARN, never a font the template lacks |
| `COSMETIC_TEX` | a miss now reaches the literal-LaTeX gate, which is structural — self-correcting |
| `DROP_FIELDS`, `IDENTITY` | identity/bookkeeping keys, not typography; adding a property to Word cannot make these wrong |
| `NOISE_AXES` | the axes step 4 documents as export noise; used only to rank a WARN, never to reject |

### 3e. What remains genuinely un-generic

- **`gate_placeholders`' vocabulary half** — two entries, closed, now labelled as such.
- **The three-tier style resolution needs a human name once** when a template carries a
  suitable style under an unusual name. That is what `blockStyles` is for, and the WARN now
  says whether the template has any candidate at all — because when it has none,
  `blockStyles` cannot help and a **role** is the answer.

---

## 4. Where the remaining risk actually is

Not in the constants. Measured across every run:

| layer | how it holds up |
|---|---|
| measurement | solid — 3 templates, 3 models, no wrong number |
| execution | solid — pandoc reads, officecli writes, sections and styles survive |
| verification | 21 gates, each earned by a specific failure; fault-injected |
| **judgement (`pick.json`)** | **the weak point on every model tried** |

The judgement gap in one line: Haiku produced **1 role of a curated 9**; Opus produced 11 roles
and one of them renamed the first author as the paper's title; Sonnet is the first to get both
the roles and `restyle` right. Nothing in the constants caused any of that, and no constant
will fix it. What the skills can do — and now do — is make the consequence visible at the
moment the judgement is made.
