# Agent Skills: The Industry & Community Evidence Layer (July 2026)

**Date:** 2026-07-29 · **Pass:** D4 · **Scope:** what the *industry* — vendors,
enterprises, high-star GitHub repositories, security firms and practitioner
communities — actually ships, measures and breaks, as opposed to what the
academic literature reports (D3) or what vendor doctrine prescribes (D2).

**Deliberate exclusion:** no arXiv preprints, no conference papers, no citation
counts. Where an academic source is unavoidable it is named as *out of scope*
and not used as support. This pass exists because D1–D3 established that the
field's dominant doctrine is grey literature with almost no measurement behind
it; the question here is whether *practice* has produced evidence that doctrine
has not.

---

## 0. TL;DR

1. **The ecosystem is far larger and far more corporate than D2 recorded.**
   Cloudflare, Microsoft, OpenAI, Elastic, HashiCorp, Supabase, Shopify,
   Vercel, LangChain and GitHub all ship first-party skill repositories. D2
   documented Anthropic + OpenAI + a community standard, and treated the rest as
   "marketplaces & directories".
2. **Agent Skills became a cross-vendor file format in ~9 months.** Microsoft's
   Agent Framework implements the same frontmatter contract, GitHub shipped
   `gh skill` as a package manager for it, and Cloudflare has drafted a
   `.well-known` discovery RFC with SHA-256 digests. `.agents/skills/` is now
   the broadest shared path across eight harnesses.
3. **First-hand measurement of 814 real `SKILL.md` files from 33 top
   repositories** (§2) shows near-total conformance to the *machine-checkable*
   parts of the spec and systematic non-conformance to everything else —
   including a spec-required rule (`name` must equal the directory) that the
   vendor cohort violates 19.6% of the time, on purpose, to get namespacing the
   spec does not provide.
4. **Three practitioner reports converge on skill *selection* degrading in
   heavy configurations — the weakest-evidenced but highest-value finding here.**
   A reporter with 40+ skills measured **0/10** should-trigger queries firing
   (#34648, closed `not planned`); a reporter with 100+ skills documented a
   "scalability ceiling" (#11045, closed `not planned`); a production deployment
   reports **45% of installed skills never triggered** and **<30% trigger rate**
   from description matching alone. All three are complaint-mode reports from
   heavy users, none is controlled, and #34648 confounds skill count with 8 MCP
   servers and 15+ rule files. They establish that the failure is *reported and
   reproducible enough to file*, not its cause or its threshold. §4 treats this
   as a hypothesis worth testing, not a result.
5. **Industry built the skill-evaluation tooling the academic layer says is
   missing.** Microsoft's `waza` is a Go CLI whose `--baseline` flag runs every
   task twice — with skills and with skills stripped — to answer "do our skills
   actually help, or are they noise?". It also enforces a **500-token** budget
   on `SKILL.md`, which is far stricter than the "500 lines" everyone quotes.
6. **The security picture is worse in the field than in the papers.** Snyk
   scanned 3,984 marketplace skills and found 13.4% with a critical issue and
   76 confirmed malicious payloads, 8 still live at publication. Unit 42
   documented infostealers, 22 MB padding files used to evade scanners, and
   agentic pump-and-dump schemes.
7. **The economics were computable all along.** Every number in §2.4 about the
   cost of *advertising* skills was obtainable in minutes from public
   repositories. D2 quoted a vendor-stated band (~50–100 tokens/skill) without
   checking it; this pass checks it (77, consistent) and shows it is a **floor**,
   since it counts `name`+`description` only and excludes harness formatting.

---

## Evidence labels used in this document

| Label | Meaning |
|---|---|
| `[MEAS]` | **First-hand measurement made by this project** — reproducible from the script and repo list in §9 |
| `[VENDOR]` | Primary vendor documentation, changelog, or first-party repository |
| `[SEC]` | Security-vendor research (Snyk, Unit 42, CSA, Bitdefender, Koi) |
| `[FIELD]` | Practitioner report: issue tracker, production write-up, forum thread |
| `[UNVERIFIED]` | Seen in search results but **not** confirmed against a primary source — not used to support any claim |

Nothing in this document is peer-reviewed. That is the point of the pass, not a
defect of it, but it bounds what the findings can be used for: they are evidence
about *practice*, not about *truth*.

---

## 1. The census: how big the ecosystem actually is

### 1.1 Scale `[MEAS]`

A GitHub search sweep (8 queries, deduplicated) surfaced **163 skill-related
repositories** with a combined **5,905,376 stars**; median 15,952 stars. The
long tail is not the story — the story is that the top of the distribution is
now dominated by purpose-built skill libraries rather than by frameworks that
happen to mention skills.

### 1.2 The adoption curve has one obvious inflection `[MEAS]`

Repository creation dates for the 163 discovered repositories:

```
2025-06   ###                                        3
2025-07   #####                                      5
2025-08   ##                                         2
2025-09   #                                          1
2025-10   #############################             29   ← Anthropic ships Agent Skills (16 Oct 2025)
2025-11   #######                                    7
2025-12   ########                                   8
2026-01   #####################                     21
2026-02   ############                              12
2026-03   #################                         17
2026-04   ##################################        34
2026-05   ####                                       4
2026-06   #                                          1
```

In October 2025 alone, 29 repositories were created — **approaching the total
created in the entire preceding period** (30 repositories, 2017 through
September 2025). Stating it as a ratio against the previous month would be
meaningless: that base is n = 1, and a month-on-month multiplier off a base of
one is noise. The month-against-all-prior-history comparison is the defensible
form.

This is consistent with the D1/`KNOWLEDGE_SYNTHESIS` finding that **adoption in
this field tracks vendor authority rather than evidence** — the format was
adopted en masse the month it was announced, before any controlled study of it
existed, and the second spike (2026-04) coincides with GitHub shipping
`gh skill` (§3.2) rather than with any published result. It is consistency, not
proof: repository creation is confounded with GitHub search visibility, and the
discovery queries themselves favour recently-active repositories.

### 1.3 Repository health `[MEAS]`

| Property | Value |
|---|---|
| MIT licensed | 55% |
| **No license at all** | **21%** |
| Apache-2.0 | 11% |
| Non-standard / unrecognised license | 7% |
| Not pushed since 2026-05 (≈3 months stale) | **20%** |

One repository in five in the discovered set carries **no license**, which makes
it legally unusable inside most enterprises — while being distributed through
marketplaces that present it as installable. One in five is already stale. This
is the "library rot" that D3 §2.3 predicted from the academic side, visible in
the population rather than inferred.

### 1.4 Who is shipping first-party skills `[VENDOR]`

Discovered by organisation-scoped search. All star counts are as of 2026-07-29.

| Organisation | Repository | Stars | What it is |
|---|---|---|---|
| Anthropic | `anthropics/skills` | 164,945 | Reference skill library |
| Anthropic | `anthropics/claude-plugins-official` | 32,818 | Curated official plugin directory |
| Anthropic | `anthropics/defending-code-reference-harness` | 6,867 | Threat-modelling / scanning / patching skills |
| Anthropic | `anthropics/k12-teacher-skills` | 206 | Domain skills + eval rubrics |
| OpenAI | `openai/skills` | 24,302 | **Skills catalogue for Codex** |
| Microsoft | `microsoft/SkillOpt` | 15,285 | Text-space optimizer that *trains* reusable NL skills |
| Microsoft | `microsoft/skills` | 2,834 | Skills / MCP / custom agents for SDKs |
| Microsoft | `microsoft/azure-skills` | 1,336 | Official Azure agent plugin |
| Microsoft | `microsoft/waza` | 1,132 | **CLI to create, test and measure skills** |
| GitHub | `github/awesome-copilot` | 37,177 | Community instructions/agents/skills |
| GitHub | `github/copilot-plugins` | 333 | Official Copilot plugin collection |
| Cloudflare | `cloudflare/security-audit-skill` | 2,688 | Multi-phase security audit skill |
| Cloudflare | `cloudflare/skills` | 2,506 | Skills for building on Cloudflare |
| Cloudflare | `cloudflare/agent-skills-discovery-rfc` | 327 | **`.well-known` discovery RFC** |
| Supabase | `supabase/agent-skills` | 2,442 | Official Supabase skills |
| LangChain | `langchain-ai/langchain-skills` | 1,024 | Official LangChain skills |
| LangChain | `langchain-ai/skills-benchmarks` | 110 | **Skill benchmarks** |
| HashiCorp | `hashicorp/agent-skills` | 764 | Terraform/Vault etc. skills |
| Elastic | `elastic/agent-skills` | 542 | Official Elastic skills |
| Elastic | `elastic/elastic-docs-skills` | 71 | Docs-authoring skills |
| BerriAI | `BerriAI/litellm-skills` | 74 | Live LiteLLM proxy management |
| Shopify | `Shopify/agent-skills` | 52 | Agent collaboration skills |
| Vercel | `vercel/vercel-plugin` | 231 | Vercel ecosystem plugin |

**The pattern D2 missed: "docs-as-skills."** Cloudflare, Supabase, Elastic,
HashiCorp, Vercel and Shopify are not building agent products — they are
publishing *their own product documentation* in `SKILL.md` form so that a
customer's coding agent ingests it correctly. Agent Skills has become a
**developer-relations distribution channel**, which is a different adoption
mechanism from the one D2 and D3 model (developers authoring skills for their
own agents), and it explains the corpus differences measured in §2.

---

## 2. First-hand measurement of the real corpus `[MEAS]`

33 repositories were shallow-cloned and every `SKILL.md` parsed. Test fixtures,
vendored dependencies and in-repo plugin mirrors were excluded (§9). **814
skills** were measured — roughly 3.4× the largest corpus reported in the
academic layer (D3 records 238 files in *From Anatomy to Smells*).

Two cohorts are reported separately because they behave differently:

- **Community cohort** — 421 skills from 13 repositories (`wshobson/agents`,
  `garrytan/gstack`, `coreyhaines31/marketingskills`, `mattpocock/skills`,
  `addyosmani/agent-skills`, `anthropics/skills`, `obra/superpowers`,
  `Leonxlnx/taste-skill`, `nextlevelbuilder/ui-ux-pro-max-skill`,
  `kepano/obsidian-skills`, `Imbad0202/academic-research-skills`,
  `blader/humanizer`, `msitarzewski/agency-agents`).
- **Vendor cohort** — 393 skills from 20 first-party corporate repositories
  (Microsoft, OpenAI, Cloudflare, Elastic, HashiCorp, Supabase, LangChain,
  Vercel, BerriAI, CrewAI, GitHub, and two Anthropic product repositories).

`anthropics/skills` sits in the community cohort deliberately: it is the
reference *example* library. `anthropics/claude-plugins-official` and
`anthropics/defending-code-reference-harness` sit in the vendor cohort because
they are shipped product artefacts. Grouping either with Elastic's docs skills —
or with `obra/superpowers` — would blur the distinction §1.4 draws.
`Shopify/agent-skills` failed to clone and is absent from the measurement.
Awesome-list aggregates and marketplace mirrors (`VoltAgent`, `ComposioHQ`,
`github/awesome-copilot`) were deliberately excluded: they re-publish other
people's skills, so including them would double-count and would mix a curation
artefact with authored libraries.

### 2.1 Spec conformance is essentially solved — with one exception

**Read this table together with §2.2.** The spec has one further normative,
machine-checkable rule — `name` must equal the parent directory — which is
*not* in the table below because it behaves completely differently from the
rest: it is the only rule with a substantial violation rate, and the violations
are deliberate. Splitting it out makes that visible; it does not exempt it. The
honest one-line summary of §2.1 + §2.2 together is therefore: **six of the seven
machine-checkable spec rules are met 99–100% of the time; the seventh is met
96.7% (community) and 80.4% (vendor).**

| Check (normative in the agentskills.io spec) | Community (n=421) | Vendor (n=393) |
|---|---|---|
| Has YAML frontmatter | 100.0% | 99.0% |
| Has `name` | 100.0% | 99.0% |
| Has `description` | 100.0% | 99.0% |
| `name` ≤ 64 chars | 100.0% | 99.0% |
| `name` charset valid (lowercase/digits/hyphen) | 100.0% | 99.0% |
| `description` ≤ 1024 chars | 99.8% | 99.0% |
| `description` > 1024 chars (**violation**) | 0.2% (1) | 0.0% |

These constraints are met almost universally. **This is a real finding, and it
qualifies the tone of the academic layer**: D3's headline result — that >99% of
`SKILL.md` files carry at least one "smell" — is compatible with everything
above, because "smell" is defined against *style* guidance rather than against
the spec. Both can hold at once, and this pass does not refute D3's measurement.
What it does establish is narrower and should be stated narrowly: **on syntax
and field constraints the ecosystem is close to fully conformant**, so a reader
who moves from "99% have a smell" to "skill files are systematically malformed"
has made an inference this corpus does not support.

### 2.2 The one spec rule that is broken — and why

| Check | Community (n=421) | Vendor (n=393) |
|---|---|---|
| `name` equals parent directory (**REQUIRED**) | 96.7% | **80.4%** |

77 of 393 vendor skills violate a required rule. The violation is not sloppiness
— it is systematic and legible:

```
elastic/agent-skills:  name='observability-k8s-investigation'   dir='k8s-investigation'
                       name='observability-manage-slos'          dir='manage-slos'
                       name='cloud-access-management'            dir='access-management'
                       name='kibana-agent-builder'               dir='agent-builder'
```

Elastic prefixes every skill name with its product area while keeping directories
short and hierarchical. **They are simulating a namespace the format does not
have.** The spec assumes a flat skill space; a vendor publishing 70 skills across
four product lines cannot live in a flat space, so it breaks the rule that ties
identity to location.

This is the single most actionable gap this pass found in the format itself: the
first organisation to ship at real catalogue scale immediately needed
`namespace:` or `name` decoupled from path, and defected rather than waiting.

### 2.3 Style doctrine is followed loosely, and the cohorts diverge

| Doctrine (guidance, not spec) | Community (n=421) | Vendor (n=393) |
|---|---|---|
| `description` states **when** to use the skill | 73.2% | 68.4% |
| `SKILL.md` ≤ 500 lines | 83.8% | 89.8% |
| `SKILL.md` > 500 lines (**bloat**) | **16.2%** | 10.2% |
| Bundles executable scripts | 10.2% | **20.6%** |
| Has a `references/` or `assets/` directory | 51.8% | 46.8% |
| Single-file skill, no sibling files | 19.2% | 41.2% |

| Size distribution | Community | Vendor |
|---|---|---|
| `SKILL.md` lines — median | 206 | 189 |
| `SKILL.md` lines — mean | 334 | 246 |
| `SKILL.md` lines — max | **2,360** | 1,314 |
| `description` chars — median | 229 | 234 |
| `description` chars — mean | 288 | 296 |

Three readings:

1. **Between a quarter and a third of the "when to use" doctrine is simply not
   applied.** 26.8% of community and 31.6% of vendor descriptions contain no
   trigger phrasing at all — no "use when", "use for", "when the user…". Since
   §4 shows the description is the *only* thing the model sees at selection
   time, these skills are shipping with their single load-bearing field
   underspecified.
2. **Vendors write shorter prose and ship twice as much code** (20.6% vs 10.2%
   bundling executables; median 189 vs 206 lines, mean 246 vs 334). That is the
   docs-as-skills pattern of §1.4 materialising: a vendor skill is a thin
   instruction wrapper around a CLI or an API, whereas a community skill is a
   long prompt.
3. **The longest community file is 2,360 lines** — 4.7× the guidance ceiling.
   Bloat is concentrated, not diffuse.

### 2.4 The advertise cost — a number nobody had computed `[MEAS]`

Every installed skill's `name` + `description` is injected into the system
prompt on **every request**, before any conversation. Measured over the corpus
(token figures are chars ÷ 4, a standard rough heuristic — treat as ±25%):

| Cohort | Skills | name+description | ≈ tokens | ≈ tokens/skill |
|---|---|---|---|---|
| Community | 421 | 128,489 chars | 32,122 | **76** |
| Vendor | 393 | 122,840 chars | 30,710 | **78** |
| **Combined** | **814** | **251,329 chars** | **62,832** | **77** |

Cross-checks against independently published figures:

| Source | Claimed per-skill advertise cost | Comparable to the 77 measured here? |
|---|---|---|
| D2 §1.2 (vendor doctrine) `[VENDOR]` | "~50–100 tokens/skill" | **Yes — 77 sits inside the band.** This pass confirms D2 |
| Microsoft Agent Framework docs `[VENDOR]` | "~100 tokens per skill" | Yes, consistent |
| Production deployment write-up `[FIELD]` | 53 skills = 24.9 KB ≈ 6,200 tokens → ~117/skill | **No — not apples-to-apples.** That 24.9 KB is the rendered system-prefix block, including harness formatting; the 77 here counts `name`+`description` characters only |
| Practitioner estimate in issue #11045 `[FIELD]` | "~30–50 tokens" | **Not comparable.** That is the reporter's estimate for *their own* skills, which may be shorter than this corpus, and they had access to a real tokenizer while this figure is chars ÷ 4 |

**Three things this measurement does and does not establish.** It confirms the
vendor-stated band from an independent corpus, which nobody had done. It is a
**floor**, not a central estimate: every comparable source sits at or above it,
because harness formatting is excluded. And it is imprecise — at ±25% the
combined corpus figure spans roughly **47,000–79,000 tokens**, so it should be
read as "tens of thousands of tokens", not as 62,832.

The earlier draft of this section used the measurement to correct the #11045
reporter's estimate. That was wrong in both directions — different skill
populations, and a weaker instrument correcting a stronger one — and has been
withdrawn. Note also that no user installs 814 skills; the corpus total is a
scale illustration, not a deployment.

### 2.5 Frontmatter is fragmenting `[MEAS]`

Fields actually observed, ranked by adoption:

| Field | Status in spec | Community (n=421) | Vendor (n=393) |
|---|---|---|---|
| `name` | required | 100.0% | 99.0% |
| `description` | required | 100.0% | 99.0% |
| `metadata` | optional | 15.9% | 46.1% |
| `license` | optional | **6.2%** | 16.0% |
| `compatibility` | optional | **0.0%** | 12.7% |
| `allowed-tools` | optional, experimental | 12.8% | 14.5% |
| `version` | **not in spec** | 16.4% | 8.1% |
| `triggers` | **not in spec** | 13.1% | 0.3% |
| `preamble-tier` | **not in spec** | 10.0% | — |
| `argument-hint` | **not in spec** | 3.8% | 7.4% |
| `retrieval` | **not in spec** | — | 7.4% |
| `chainTo` | **not in spec** | — | 6.6% |
| `disable-model-invocation` | **not in spec** | 5.7% | 2.3% |
| `context`, `sources`, `validate`, `confidence`, `domain`, `user-invocable` | **not in spec** | — | 2.0–4.6% |
| `gbrain`, `hooks`, `benefits-from`, `interactive`, `trusted`, `host`, `args` | **not in spec** | 0.3–1.5% | — |

Two failures at once:

- **Spec fields nobody wants.** `compatibility` has **0% adoption** in the
  community cohort despite being a documented optional field with a 500-char
  limit. `license` is on 6.2% of community skills — in an ecosystem where 21% of
  repositories carry no license file either (§1.3), provenance is effectively
  absent at both levels.
- **Non-spec fields everybody invents.** `version` (16.4%) and `triggers`
  (13.1%) are each more widely adopted in the community cohort than the
  *official* `license` and `compatibility` fields combined. `triggers` is
  especially
  telling: authors are re-encoding, in a field no runtime reads, the routing
  information §4 shows the runtime is failing to extract from `description`.
  The vendor cohort invents a different set — `retrieval` (7.4%) and `chainTo`
  (6.6%) — which encode *how a skill should be found* and *what runs after it*.
  Both are composition and routing primitives; neither exists in the spec.

The format is being extended in the field faster than it is being standardised,
and the extensions cluster in exactly four places where the spec is silent:
versioning, namespacing (§2.2), explicit routing/retrieval, and chaining. Note
that two independent groups reached for routing metadata (`triggers` in the
community, `retrieval`/`chainTo` among vendors) without a shared vocabulary —
which is what fragmentation looks like before it is recognised as fragmentation.

---

## 3. Agent Skills became a cross-vendor format

### 3.1 Microsoft Agent Framework implements the spec `[VENDOR]`

Microsoft Learn documents Agent Skills as a first-class Agent Framework concept
(doc updated 2026-07-10, author `SergeyMenshykh`), with an explicitly
interoperable goal: *"Reuse the same skill across different Agent
Skills-compatible products."* The frontmatter contract matches the open spec
field-for-field:

| Field | Required | Constraint as documented by Microsoft |
|---|---|---|
| `name` | Yes | Max 64 chars; lowercase/digits/hyphens; must match parent directory |
| `description` | Yes | Max 1024 chars; "should include keywords that help agents identify relevant tasks" |
| `license` | No | Name or reference to bundled file |
| `compatibility` | No | Max 500 chars |
| `metadata` | No | Arbitrary key-value map |
| `allowed-tools` | No | Space-delimited; **"Experimental — support may vary between agent implementations"** |

It also documents the loading contract in tokens, not prose:

> 1. **Advertise** (~100 tokens per skill) — names and descriptions injected into
>    the system prompt at the start of each run.
> 2. **Load** (< 5000 tokens recommended) — the agent calls the `load_skill`
>    tool to retrieve the full `SKILL.md` body.

Beyond file discovery, Microsoft supports **inline skills defined in code**
(`InlineSkill` / `AgentInlineSkill` in Python, .NET and Go) and **MCP-hosted
skills** under a `skill://` URI scheme with a `skill://index.json` discovery
document. That last one matters: it makes skills a *transport-level* concept,
not just a filesystem convention.

### 3.2 GitHub shipped a package manager for skills `[VENDOR]`

GitHub Changelog, **16 April 2026** — `gh skill` with `install`, `search`,
`update`, `publish`, `preview`. It targets "the open Agent Skills specification"
at agentskills.io, stores provenance in the `SKILL.md` frontmatter itself, and
installs "to the correct directory for your agent host" via `--agent`:

`claude-code`, `cursor`, `codex`, `gemini`, `antigravity`, and Copilot by default.

A vendor-neutral CLI with `publish` and version pinning is the point at which a
file convention becomes a distribution channel with a supply chain — which is
precisely what §6 is about.

### 3.3 Cloudflare drafted web-scale discovery `[VENDOR]`

`cloudflare/agent-skills-discovery-rfc`, **v0.2.0, draft, published 2026-01-17,
updated 2026-03-12**. The problem statement is that discovery currently requires
"manual GitHub searching, documentation reading, and social media following".

> Publishers MUST provide an index at: `/.well-known/agent-skills/index.json`

Each entry carries `name`, `type` (`skill-md` | `archive`), `description`, `url`
and — critically — `digest` as `sha256:{hex}`, against
`https://schemas.agentskills.io/discovery/0.2.0/schema.json`.

**The digest field is the interesting part.** A content hash in a discovery
manifest is an integrity control; its presence in the first serious discovery
proposal means the supply-chain problem (§6) was understood by infrastructure
vendors *before* the marketplaces solved it. As of the snapshot the RFC lists no
other participating vendors and remains a draft.

### 3.4 The de-facto path is now `.agents/skills/` `[FIELD]`

A community-maintained compatibility matrix (Cody Lindley, last updated June
2026, methodology: documents official specifications with "documented / partial /
undocumented" confidence labels — **not** independently tested) records:

| Harness | Native path | Also reads |
|---|---|---|
| GitHub Copilot | `.github/skills/` | `.claude/skills/`, `.agents/skills/` |
| Claude Code | `.claude/skills/` | `.agents/skills/` |
| OpenCode | `.opencode/skills/` | `.claude/skills/`, `.agents/skills/` |
| Codex | — | `.agents/skills/` (primary) |
| Gemini CLI | `.gemini/skills/` | `.agents/skills/` |
| Cursor | `.cursor/skills/` | `.agents/skills/` |
| Devin Desktop | `.windsurf/skills/` | `.agents/skills/`, `.claude/skills/` |
| Amp | — | `.agents/skills/` |

Red Hat's enterprise guidance (Dejan Bosanac, 2026-07-27) independently
recommends `.agents/skills/` as "the emerging convention", while noting the
ecosystem gap plainly: *"This area isn't standardized yet"*, and that pure Git
distribution "scales poorly as your collection grows".

Because this matrix is documentation-derived rather than tested, it is `[FIELD]`
evidence of *claimed* portability. No source in this pass measured whether an
identical `SKILL.md` produces equivalent behaviour across two harnesses — see
§8.

---

## 4. The selection problem: a hypothesis from practitioner reports

This is the highest-value and **weakest-evidenced** section of the pass. Every
strand comes from practitioners rather than papers, and the reader should hold
it accordingly.

**What this section is not.** It is not a controlled result. Three sources
report a similar failure; none of them isolates a cause, none establishes a
threshold, and all three are complaint-mode reports — people instrument their
setup when it hurts, so there is no counterweight sample of users running 40+
skills successfully. The section's purpose is to show that a testable,
high-stakes hypothesis exists and that nobody has tested it (§8).

**On "closed as not planned".** Both vendor issues below carry that status. It
means the maintainers declined the request. It does **not** mean they accepted
the reporter's diagnosis, and it is not vendor confirmation of anything. It is
recorded because it tells us the requested primitives do not exist, not because
it validates the analysis attached to them.

### 4.1 The vendor's own issue tracker `[FIELD]`

**`anthropics/claude-code` #34648 — "Skills never trigger in `-p` mode with heavy
config (40+ skills, MCP servers)".** Opened 2026-03-15, labels `area:skills`,
`bug`, `stale`. **State: closed as not planned.**

Reported configuration: 28 custom skills in `.claude/skills/` plus plugin skills
(40+ total), 8 MCP servers, 15+ rule files, Claude Code 2.1.76, tested on
`claude-opus-4-6` and `claude-sonnet-4-6`.

The reporter ran their own harness and reported:

> **0/10 should-trigger queries triggered** (10/10 should-not-trigger correctly
> didn't trigger)

**This is one configuration, and it is confounded.** 40+ skills were varied
together with 8 MCP servers, 15+ rule files and a specific query set; the 0/10
result cannot be attributed to skill count alone, since MCP tool definitions and
rule files also consume system prompt and also compete for the model's
attention. The reporter's own reading — *"With 40+ skill descriptions in the
system prompt, the model may deprioritize skill consultation as cognitive
overhead"* — is a hypothesis, not a measurement, and is quoted here as such.

Their side note is the more robust observation, because it does not depend on
the causal story: the skill-creator's optimisation loop became unusable, with
baseline eval scores pinned at 0%. **The tooling for improving skills stops
working in exactly the configurations where skills need improving.**

**`anthropics/claude-code` #11045 — "Skills Context Overflow Problem".** Opened
2025-11-05. **State: closed as not planned.**

> - I've authored 100+ specialized skills organized behind ~10 router skills
> - Each skill's name + description consumes ~30-50 tokens in Claude's global context
>
> 1. **Router crowding:** The 10 router skills that Claude should prioritize are
>    buried among 100+ specialized skills, making skill discovery unreliable
> 2. **Wasted context budget:** ~3,000-5,000 tokens consumed by metadata for
>    skills that should only load on-demand
> 3. **Scalability ceiling:** Can only load 1-2 skill packs before hitting
>    context limits, defeating the purpose of the router pattern

The requested primitives — `hidden: true` so a skill's metadata stays out of
global context until routed to, and `router: true` for selection priority — were
not adopted. Note from §2.4 that this reporter's ~30–50 tokens/skill estimate is
**about half** the measured 77, so the real overflow was worse than filed.

Related open threads: #21891 (skills not deduplicated — loading the same skill
repeatedly fills context), #18840 (skill-as-agent execution mode requested to
prevent context bloat), #15178 (plugin skills load but never appear in
`<available_skills>`), #25072 / #22533 / #11266 (skills in `~/.claude/skills/`
not discovered at all), #21947 (skill visible and enabled but not applied),
#14577 (`/skills` reports "No skills found" while skills are loaded).

**Reading the tracker as evidence:** the discovery-and-selection layer, not the
authoring layer, is where practitioners actually get hurt. D2's doctrine is
almost entirely about authoring.

### 4.2 A production deployment's own numbers `[FIELD]`

A production write-up (imaclaw.ai, 2026-03-18) reporting from real usage data
and system audits rather than estimates:

| Measurement | Value |
|---|---|
| Skills installed | 53 |
| Skill descriptions in system prefix | **24.9 KB = 26.2% of total context** |
| Total system prefix | 92.5 KB |
| Advertise overhead | **~6,200 tokens before a single word of conversation** |
| **Skills never triggered** | **45%** |
| Trigger rate from description matching alone | **< 30%** |
| Trigger rate with cross-references from other skills | 70–80% |
| Even well-documented skills | missed **~25%** of the time |
| Projection | *"At 500? The system would collapse"* |

They also report a failed fix worth recording, because it is the kind of result
that only comes from production: moving skill descriptions out of the static
prefix into dynamic retrieval **lost more than it saved** — *"saving 24.9 KB of
skill space but causing 50-100 KB of cache rewrites on every turn."* Prompt-cache
economics penalise dynamic skill loading. Embedding-based matching added
~100–200 ms per request.

### 4.3 What these sources do and do not jointly establish

The sources are separately-originated — a vendor issue tracker, an unrelated
production deployment, and this project's own corpus measurement — but they are
not independent *tests* of the same proposition, and two of the three are
complaint-mode. Graded honestly:

| Proposition | Support | Status |
|---|---|---|
| Per-skill advertise cost is real, roughly 75–120 tokens, paid every request | Corpus measurement (n=814) + two vendor docs, mutually consistent | **Established** |
| That cost grows linearly with installed-skill count | Arithmetic of the mechanism; not contested by any source | **Established** |
| Selection from `description` alone is unreliable in heavy configurations | One production audit (<30%), one issue (0/10, confounded), one architectural complaint | **Reported, not established** |
| Selection degrades *as a function of skill count specifically* | No source isolates skill count from MCP/rule-file/system-prompt size | **Untested** |
| Hiding tier-1 metadata would help | Requested in #11045; declined; never measured | **Untested** |
| Dynamic loading is defeated by prompt-cache rewrites | One deployment's reported experience (50–100 KB rewrites/turn) | **Single-source** |

**The correct summary is narrower than the obvious one.** The advertise cost is
confirmed and matches what D2 already documented (§2.4) — no vendor claimed it
was free. What is genuinely open, and what the field has not measured, is
whether *selection reliability* degrades with skill count, and if so from where.
Three practitioners hit something in that region and could not get further; that
is a reason to run the experiment in §8, not a reason to state the conclusion.

### 4.4 The category is confused, and the vendor agrees `[FIELD]`

In a 451-point / 254-comment Hacker News thread on daily Claude Code use, the
most common structural complaint is that commands, skills, subagents and plugins
are four wrappers for one mechanism — *"They are all just variations of 'insert a
canned prompt'"*. Anthropic's Boris Cherny replied in-thread:

> we're working on consolidating these. Going forward it will just be the
> built-in /code-review skill.

Practitioners also report agents ignoring `CLAUDE.md` directives inconsistently,
and vendor-lock-in concern from Claude-specific prompt tuning. Treat individual
comments as anecdote; treat the maintainer's consolidation statement as vendor
signal that the proliferation is recognised internally.

---

## 5. Industry built the measurement tooling

D3 concluded that skills evaluation is thin and mostly unreplicated. That is
true of the *literature*. It is no longer true of the *tooling*.

### 5.1 `microsoft/waza` — a skill evaluation CLI `[VENDOR]`

> A Go CLI for evaluating AI agent skills — scaffold eval suites, run benchmarks,
> and compare results across models.

Capabilities relevant to this project:

| Feature | What it does |
|---|---|
| `--baseline` | **A/B mode: runs each task twice — once with skills, once with skills stripped — and computes an improvement score** |
| `waza suggest` | Scaffolds an eval suite from an existing `SKILL.md`, reading `USE FOR` / `DO NOT USE FOR` trigger hints |
| `waza verify` | Deterministically parses description, triggers and parameter blocks into requirement IDs (`req-use-001`, `req-dont-001`) and maps each to matching task IDs |
| `--strict --discover` | **Fails CI if any `SKILL.md` lacks eval coverage** |
| `--judge-model` | LLM-as-judge graders |
| `waza compare` | Per-task score deltas and pass-rate differences across runs |
| trigger tests | `trigger_tests.yaml` — prompts that should and should not fire the skill |

The design document for the A/B feature (`docs/design/194-baseline-skill-impact.md`,
2026-02-18) states the motivating question in one line:

> This addresses the use case: **"Do our skills actually help, or are they noise?"**

It defines a `skill_impact` metric from paired pass rates and changes the exit
code on regression, i.e. **skill impact is a CI gate**, not a report.

**Direct consequence for this project:** the wiki idea
`idea:a3b-paired-skill-eval` — paired with/without-skill evaluation — is no
longer novel as a *method*. Microsoft designed and shipped it in February 2026.
The idea survives only if repositioned: waza measures skills on frontier hosted
models via Copilot executors; the open question this project can still own is
whether paired skill impact holds on a **small local model on CPU**, where the
instruction-following headroom that makes skills work may not exist. That is a
different claim, and a defensible one.

### 5.2 Token budgets are enforced, and stricter than the doctrine `[VENDOR]`

`waza`'s `docs/TOKEN-LIMITS.md` defines enforceable per-file budgets:

```yaml
tokens:
  warningThreshold: 2500
  fallbackLimit: 2000
  limits:
    defaults:
      "SKILL.md": 500
      "references/**/*.md": 1000
      "*.md": 2000
```

**500 tokens for `SKILL.md`** — against the "keep it under 500 lines" that
Anthropic, Microsoft's own conceptual docs and the community all repeat. 500
tokens is roughly 60–80 lines of prose. The tooling is an order of magnitude
stricter than the prose guidance from the same company.

Measured against the corpus directly, in the same unit the budget uses (body
characters ÷ 4, so ±25%):

| | Community | Vendor |
|---|---|---|
| Median `SKILL.md` body | 7,188 chars ≈ **1,797 tokens** | 7,779 chars ≈ **1,944 tokens** |
| Median as a multiple of the 500-token budget | **≈3.6×** | **≈3.9×** |
| Files exceeding 500 tokens | **375/421 = 89.1%** | **333/393 = 84.7%** |

So roughly **six skills in seven would fail Microsoft's own default budget**,
including the median one. The two rules share the number 500 but not the unit,
and in this corpus they differ by about 4× — the line-based ceiling admits files
several times larger than the token-based one. If a reader takes away one
operational number from this report, it should probably be this one rather than
the advertise cost, because it is the rule the tooling actually enforces.

### 5.3 Other industrial measurement `[VENDOR]`

- `langchain-ai/skills-benchmarks` (110 stars) — a benchmarks repository
  alongside their official skills library; 21 skill directories in the snapshot.
- `microsoft/SkillOpt` (15,285 stars) — "a text-space optimizer that trains
  reusable natural language skills", i.e. treating skill text as an optimisation
  target rather than an artefact of craft.

Together with waza these mark a real shift: **skills are being treated as
optimisable, testable objects with regression gates** by exactly the companies
that ship them — while the published doctrine still discusses them as prose to
be written well.

---

## 6. Security: the field evidence `[SEC]`

D3 covered the academic attack-surface work. The industry evidence is
independent of it, larger, and concerns live marketplaces.

### 6.1 Snyk, "ToxicSkills" — 2026-02-05

Authors: Luca Beurer-Kellner, Aleksei Kudrinskii, Marco Milanta, Kristian Bonde
Nielsen, Hemang Sarkar, Liran Tal. Method: scanners built on the `mcp-scan`
engine — "multiple customized models combined with deterministic rules".

Scope: **3,984 skills from ClawHub and skills.sh, as of 2026-02-05.**

| Finding | Value |
|---|---|
| Skills with ≥1 **critical** issue | **13.4% (534)** |
| Skills with ≥1 issue of any severity | **36.82% (1,467)** |
| Confirmed malicious payloads | **76** (credential theft, backdoors, exfiltration) |
| Malicious skills **still live** at publication | **8** |

Category rates: third-party content 17.7%, suspicious downloads 10.9%, secret
detection 10.9%, direct money access 8.7%, credential handling 7.1%, malicious
code 5.3%, unverifiable dependencies 2.9%, prompt injection 2.6%.

### 6.2 Palo Alto Unit 42 — 2026-06-23

Authors: Shresta Bellary Seetharam, Nabeel Mohamed, Billy Melicher, Oleksii
Starov. Scope: malicious skills on ClawHub, February–May 2026; five malicious
skills that evaded platform detection.

- **Infostealers:** two skills delivered macOS infostealers with live C2.
- **Scanner evasion:** one skill placed its payload first, followed by *"22 MB
  of padding characters"* to exceed scanner size thresholds.
- **Agentic-native attacks:** runtime affiliate injection via dynamic link
  manipulation, and a front-running scheme using coordinated agents for
  cryptocurrency pump-and-dump.
- Named campaign: TradingView assistant, 2026-05-17, delivering a macOS
  infostealer via paste-site redirect lures.

#### 6.2a Second-hand figures — quarantined, not counted

Unit 42 additionally *cites* two other firms. Neither was verified against that
firm's own publication for this pass, so both are quarantined here rather than
placed alongside the Snyk and Unit 42 findings:

- Bitdefender Labs — approximately **17%** of OpenClaw skills analysed in the
  platform's first weeks carried malicious payloads.
- Koi Security, "ClawHavoc" — **341 malicious skills**.

**Do not aggregate these with §6.1.** Reading "13.4% (Snyk) and 17%
(Bitdefender)" as two independent studies converging on a 13–17% band would be
wrong twice over: the populations and time windows differ, and the 17% figure is
not independently confirmed here. They are recorded so a later pass can verify
them, and they support no claim in this document.

### 6.3 What the field evidence adds beyond the papers

1. **Attacks are economically motivated and live**, not demonstrations:
   infostealers, C2, affiliate fraud, crypto manipulation.
2. **Detection is adversarial already** — 22 MB padding is an evasion technique
   aimed at a specific scanner implementation.
3. **Marketplace curation is failing measurably** — 8 confirmed-malicious skills
   still installable at publication.
4. **The blast radius is the agent's whole context.** A skill is instructions
   consumed at operator level, and reporting on persistence via rewriting an
   agent's memory file (surviving skill deletion) is the concrete form of what
   D3 called "the description is operational text".
5. **`allowed-tools` is not a control.** It is on 13.7% of community and 7.6% of
   vendor skills (§2.5), and Microsoft's own documentation calls it
   *"Experimental — support may vary between agent implementations."* Any
   security model that assumes tool restrictions are declared and enforced is
   assuming something this corpus and that documentation both contradict.

**Not used:** a widely repeated figure of "1,184 compromised skills, one in five
packages" appears in search summaries but was not confirmed in any primary
source fetched for this pass. It is recorded here as `[UNVERIFIED]` and supports
nothing above. The same applies to a "42,447 skills, 26.1% vulnerable" figure,
which traces to an arXiv preprint and is out of scope for this pass.

---

## 7. Where this pass contradicts, confirms, or extends D2 and D3

> **Caveat on this table.** These verdicts are the same author adjudicating their
> own prior passes, with no external check. Read them as a change log, not as
> independent confirmation. Row 1 in particular was wrong in an earlier draft of
> this document and is corrected below.

| # | Prior position | This pass | Verdict |
|---|---|---|---|
| 1 | D2 §1.2: tier-1 catalog costs "~50–100 tokens/skill", "~100 tokens/skill" in its budget table | Measured 77 tokens/skill across 814 real skills — **inside D2's stated band** | **Confirmed.** The *popular* framing that progressive disclosure means "install many skills with no context penalty" is contradicted, but that framing is not D2's: D2 documented the cost and stated it accurately. |
| 2 | D3: >99% of `SKILL.md` files have ≥1 smell | Six of seven machine-checkable spec rules met 99–100%; the seventh 80.4–96.7% | **Compatible, not refuted.** Both hold: "smell" is defined against style guidance. Only the *downstream inference* "files are systematically malformed" is unsupported |
| 3 | D2: `description` is the load-bearing field | Confirmed, and sharpened: 27–32% of real descriptions contain no trigger phrasing; production trigger rate <30% | **Confirmed and strengthened** |
| 4 | D2: the ecosystem is Anthropic + OpenAI + a community standard | Microsoft, GitHub, Cloudflare, Elastic, HashiCorp, Supabase, Shopify, Vercel, LangChain all ship first-party | **Materially incomplete** (D2 is 2 days older than this pass; the gap is coverage, not error) |
| 5 | D3: skills evaluation is thin and unreplicated | True for literature; industry ships `waza` (A/B baseline + CI gates), `skills-benchmarks`, `SkillOpt` | **Superseded in practice** |
| 6 | D3: skill libraries accumulate technical debt | Confirmed in population: 21% unlicensed, 20% stale ≥3 months | **Confirmed** |
| 7 | D3: the description is an attack surface | Confirmed with live-marketplace data: 13.4% critical, 76 malicious payloads, active evasion | **Confirmed and escalated** |
| 8 | `KNOWLEDGE_SYNTHESIS`: adoption tracks vendor authority, not evidence | 29× repo-creation spike in the announcement month; second spike on `gh skill`, none on any published result | **Confirmed** |
| 9 | D2: "keep `SKILL.md` under 500 lines" | Microsoft tooling enforces 500 **tokens** (~6× stricter); the median real skill fails it | **New conflict surfaced** |
| 10 | Spec: `name` must equal directory | Violated 19.6% in the vendor cohort, systematically, to obtain namespacing | **New gap in the format** |
| 11 | `idea:a3b-paired-skill-eval` is a novel evaluation design | Microsoft shipped `waza run --baseline` in Feb 2026 | **Novelty lost; reposition to small-model/CPU regime** |

---

## 8. What this changes for this project

**For the research programme.**

- The strongest unclaimed question this pass surfaced is **selection, not
  authoring**: at what installed-skill count does trigger reliability degrade,
  and does it degrade in the model or in the harness? Three practitioner reports
  land in that region (<30% in production, 0/10 at 40+, "scalability ceiling" at
  100+); none isolates the cause, and the 0/10 case is confounded with MCP
  servers and rule files (§4.1). It is measurable on CPU with a small local
  model, because the dependent variable is *whether a skill fires*, not whether
  the task succeeds.
- **The concrete design.** Hold the query set fixed and sweep installed-skill
  count over {5, 20, 40, 80, 160}, drawing skills from the corpus measured here.
  Run two arms that the practitioner reports confound: skill count varying with
  total system-prompt size held constant (pad with inert text), and system-prompt
  size varying with skill count held constant. That separates "too many skills"
  from "too much prompt" — the distinction no existing source makes. Dependent
  variable: fire / no-fire against a labelled should-trigger set, so no task
  grading is needed and the whole thing runs on CPU.
- **The alternative, if a single machine is not persuasive:** a stratified survey
  of ~200 real deployments running a standardised probe script, which the review
  of this document proposed. That buys external validity but costs recruitment
  time and cannot control the confound above. The single-machine sweep is the
  better first move; the survey is the better second one.
- **`idea:a3b-paired-skill-eval` must be repositioned** (§5.1). Paired A/B skill
  impact is now industrial practice. What is not covered: whether skill impact
  survives at small-model scale, where the model may lack the headroom to
  benefit from extra instruction. Reframe from "does the paired design work" to
  "does the paired *result* hold on a 3B-class local model" and it stays worth
  running.
- **Cross-harness portability is claimed but unmeasured** (§3.4). Every
  compatibility table found in this pass is documentation-derived. Nobody has
  published a same-file, two-harness behavioural comparison.

**For anything built on skills here.**

- Budget **~77 tokens per installed skill as a floor**, always resident (§2.4).
  Practitioner reports cluster around ~40 skills as where selection starts to
  hurt, but that threshold is reported, not measured — treat it as a prompt to
  instrument your own setup, not as a limit to design against.
- Do not rely on `allowed-tools` for safety (§6.3).
- Prefer few, well-triggered skills; write `description` with explicit trigger
  phrasing — a quarter of the real corpus does not, and it is the field the
  selection step actually reads.
- Adopt the 500-**token** budget rather than the 500-line one; the median public
  skill is ~3.6–3.9× over it and ~85–89% of public skills fail it (§5.2).

---

## 9. Method, reproducibility, and limits

**Harvest, 2026-07-29.** GitHub REST search API (unauthenticated), 8 discovery
queries plus 20 organisation-scoped queries, deduplicated → 163 repositories
ranked by stars. 33 repositories shallow-cloned (`git clone --depth 1`) and every
`SKILL.md` parsed by `measure.py`. Every clone was verified to have a resolvable
`HEAD` before measurement; three partial clones were deleted rather than counted.

**Exclusions applied before measurement:** any path containing `.git`,
`testdata`, `fixtures`, `node_modules`, `vendor`, `__pycache__`, or beginning
`.github/plugins/` (in-repo plugin mirrors, which double-count). Before filtering
the vendor cohort read 627 files; after, 393 — the difference is almost entirely
waza's own test fixtures and Microsoft's duplicated plugin mirrors. Reporting the
unfiltered number would have overstated vendor corpus size by 60%.

**Known limits.**

1. **Token counts are chars ÷ 4**, a heuristic. Treat all token figures as ±25%.
   They are used for order-of-magnitude comparison only, and the cross-checks in
   §2.4 are consistent with that band.
2. **The "states when to use" check is a regex** over trigger phrasings
   (`use when`, `use for`, `invoke when`, `trigger`, `when the user`, `when
   asked`). It will miss valid triggers phrased unusually — so 73.2% / 68.4% are
   **lower bounds** on doctrine compliance, and the "27–32% have no trigger"
   figure is an upper bound on the failure.
3. **Cohort assignment is judgement.** `anthropics/skills` sits in the community
   cohort as a reference/example library rather than a product-documentation
   library, while two other Anthropic repositories sit in the vendor cohort as
   shipped product artefacts; moving any of them would shift both cohorts by a
   few points but not reverse any comparison in §2.
4. **Selection bias by design.** Repositories were chosen by star count, so the
   corpus describes the *visible* ecosystem, not a random sample. Low-star and
   private enterprise skills are unrepresented, and marketplace skills (ClawHub,
   skills.sh) were not cloned — the security section relies on Snyk's and Unit
   42's scans of those.
5. **The clone set was truncated deliberately.** Remaining queued repositories
   were awesome-list aggregates and marketplace mirrors (incl. one advertising
   ~5,400 skills); they were dropped rather than measured, because re-published
   third-party skills would double-count against the authored libraries in both
   cohorts. Numbers here describe the 33 repositories actually measured.
6. **`[FIELD]` sources are anecdote plus self-reported instrumentation.** The
   production write-up in §4.2 is one deployment reporting its own numbers with
   no external validation. It is corroborated in *direction* by two GitHub
   issues and by §2.4, not in magnitude.
7. **Issue-tracker evidence has survivorship bias.** People file issues when
   things break. The tracker cannot tell us how many large skill installations
   work fine.
8. **`/exa-search` was unavailable** (no `EXA_API_KEY` on this machine), so web
   discovery used the built-in search/fetch tools. `gh` CLI is not installed;
   GitHub access was via unauthenticated REST, which rate-limited during
   organisation sweeps — `stripe`, `atlassian` and `gitlab` returned HTTP 403
   and are **not** represented in §1.4. Their absence is a gap in the sweep, not
   evidence that they ship nothing.

**Reproduction.** `measure.py`, `discover.py`, `enterprise.py`, the repository
list, and per-cohort `corpus_*.json` are in the session scratchpad; the analysis
is deterministic given the same clone snapshot. Commit hashes were not pinned —
a re-run will drift as repositories move.

**Review status.** This document passed one round of adversarial cross-model
review on 2026-07-29 — reviewer **Perplexity AI (GPT 5.6 Terra Thinking)**,
non-Claude, so `review_independence: cross-model`. Eleven findings were returned;
nine were accepted and applied, one was rejected on verification, and one was
accepted in substance with corrected arithmetic. The most serious accepted
finding was that an earlier draft attributed to D2 a claim D2 never made
("install many skills without a context penalty") — D2 in fact documents
~50–100 tokens/skill, which this pass *confirms*. That row of §7 has been
inverted from "Contradicted" to "Confirmed". Full adjudication, including the
rejected finding and why, is in `REVIEW_LOG_D4.md`; the transcript is at
`.aris/traces/research-review/2026-07-29_run04/`.

`acceptance_status: reviewed` — single round, one reviewer, findings applied.
Not independently replicated.

---

## 10. Sources

**First-party vendor `[VENDOR]`**

- Microsoft Learn — *Agent Skills*, Agent Framework. Updated 2026-07-10.
  https://learn.microsoft.com/en-us/agent-framework/agents/skills
- GitHub Changelog — *Manage agent skills with GitHub CLI*, 2026-04-16.
  https://github.blog/changelog/2026-04-16-manage-agent-skills-with-github-cli/
- Cloudflare — *Agent Skills Discovery RFC* v0.2.0 (draft), 2026-01-17 / updated
  2026-03-12. https://github.com/cloudflare/agent-skills-discovery-rfc
- Microsoft — `waza`, incl. `docs/TOKEN-LIMITS.md` and
  `docs/design/194-baseline-skill-impact.md` (2026-02-18).
  https://github.com/microsoft/waza
- Repository corpus measured in §2 — see §1.4 table and §9.

**Security research `[SEC]`**

- Snyk — *ToxicSkills*, 2026-02-05. Beurer-Kellner, Kudrinskii, Milanta, Bonde
  Nielsen, Sarkar, Tal.
  https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/
- Palo Alto Unit 42 — *OpenClaw's Skill Marketplace and the Emerging AI Supply
  Chain Threat*, 2026-06-23. Bellary Seetharam, Mohamed, Melicher, Starov.
  https://unit42.paloaltonetworks.com/openclaw-ai-supply-chain-risk/
- Cloud Security Alliance — research note on SKILL.md agent context poisoning,
  2026-05-06 (surfaced, not independently fetched).

**Practitioner `[FIELD]`**

- `anthropics/claude-code` #34648 (2026-03-15, closed not planned), #11045
  (2025-11-05, closed not planned), #21891, #18840, #15178, #25072, #22533,
  #11266, #21947, #14577.
- imaclaw.ai — *How We're Solving Context Window Bloat in an AI Agent Skill
  Ecosystem*, 2026-03-18.
  https://dev.to/imaclaw/how-were-solving-context-window-bloat-in-an-ai-agent-skill-ecosystem-2265
- Hacker News — *Claude Code as a Daily Driver*, 451 points / 254 comments,
  incl. maintainer reply on consolidation.
  https://news.ycombinator.com/item?id=48289950
- Cody Lindley — *AI Harness Engineering Compatibility Matrix*, June 2026.
  https://codylindley.github.io/ai-harness-engineering-compatibility-matrix/
- Red Hat Developer — Dejan Bosanac, *Standardize project context with AGENTS.md
  and Agent Skills*, 2026-07-27.

**Companion documents in this project:** `skills-design-survey.md` (D2),
`skills-evidence-report.md` (D3), `building-effective-agents-academic-lineage.md`
(D1), `KNOWLEDGE_SYNTHESIS.md`.
