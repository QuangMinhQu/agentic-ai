# The docx agent, driven live on its target class of model

`nvidia/nemotron-3-nano-30b-a3b` via opencode 1.17.11, 2026-08-11. Until now every
measurement in this project came from a frontier model; the agent file targets a small local
model, and `invariants.md` §11 — *prose does not land* — was earned on exactly that class.
This is the first time the rewritten skills have been driven by one.

## How to reproduce

```bash
export NVIDIA_API_KEY=$(python3 -c "import json,os;print(json.load(open(os.path.expanduser('~/.local/share/opencode/auth.json')))['nvidia']['key'])")
opencode run --agent docx -m nvidia/nvidia/nemotron-3-nano-30b-a3b \
  --dangerously-skip-permissions \
  "Ghép nội dung trong <dir>/noidung.md vào template <dir>/template.docx theo đúng format của template, rồi giao cho tôi file .docx. Đặt file kết quả ở <dir>/ketqua.docx."
```

**The model id is `nvidia/nvidia/nemotron-3-nano-30b-a3b`**, not the id written in
`~/.config/opencode/opencode.jsonc`. The config declares the model key with its vendor prefix
already inside it (`"nvidia/nemotron-3-nano-30b-a3b"` under provider `"nvidia"`), so the
reference opencode resolves is the provider name plus that whole key. Using the id as written
in the config fails with `Model not found: … Did you mean: …` **naming the identical string**,
which reads like an opencode bug and is not one.

`--dangerously-skip-permissions` is needed because the agent's bash permission is `"*": ask`
and `opencode run` is non-interactive. The explicit denies (`rm *`, `officecli load_skill*`,
webfetch, websearch, task) still apply.

## The case

`style_format_template.docx` + `style_noidung.md` + the curated map. The content carries
**16 display-math blocks**, so the build must REJECT. That is not an edge case here: no
fixture in this project is maths-free and the user's real documents have formulas, so the
REJECT is part of the ordinary path.

---

## Run 01 — the document was correct; the process was not

**Outcome: a delivered `ketqua.docx` that passes all 17 gates** — I ran them afterwards,
because the agent did not. 11 tool calls, about 5 minutes.

That is the headline and it cuts both ways. The scripts are robust enough that a mis-routed
agent which rewrote the pipeline into its own shell script still produced a GATE-PASS
document. The *agent file* did not enforce its own must-rules on this model.

### F1 — routed to the wrong skill, and the agent file said to

First tool call: `Skill "analyzing-docx-template"` on a pure build request, with a map
already sitting beside the template.

Not a model whim. The routing table had two rows that are **simultaneously true** of any
ordinary build request:

| The user has… | Skill |
|---|---|
| a template .docx, *no contract yet* | `analyzing-docx-template` |
| a content .md + a template (± contract, ± map) | `building-docx-from-template` |

…followed by *"Both in one request: run `analyzing-docx-template` first."* There is usually
no contract lying around, so row 1 is always true, and the file's own tie-break then sends
every build into a full template analysis. The agent obeyed it.

**Changed:** the table now asks one question — *is there a content .md?* — and states that a
missing contract is never a reason to analyse, because the build does not read the contract.
It reads the map.

**Not yet proven fixed.** The first relaunch after the change opened with
`Skill "building-docx-from-template"` and I recorded the fix as confirmed. That was one
observation of a run that then died, and a second relaunch opened with
`Skill "analyzing-docx-template"` again before moving on to the build skill. So the change
may have reduced the detour rather than removed it, or the two runs may just be sampling a
model that is not deterministic. One run is not a measurement; this needs several.

### F2 — it never ran the gates

`gates.py` appears **zero** times in the session. The agent wrote its own `build_script.sh`
covering Setup and BUILD, ran it, got a document, and reported success. Must-rule 4 says *a
gate you did not run is a gate that FAILed*; §11 says a sentence is the wrong enforcement
level, and this is that sentence failing exactly as §11 predicts.

**Fixed structurally:** `build_docx.py` now writes its own `$W/build.log` and runs `gates.py`
itself, writing `$W/gates.txt`. One command does build + verify. `--no-gates` exists and
announces in the output that nothing verified the document. This is the same pattern PREFLIGHT
already used: put the check inside the step that cannot be skipped, rather than beside it.

### F3 — it rewrote the pipeline into its own scripts

It wrote `analyze_template.sh` and `build_script.sh` and ran those. `build_script.sh` is a
faithful transcription of the skill's Setup + BUILD blocks with absolute paths — so
must-rule 3 ("run the scripts, do not reimplement them") was violated in letter while its
*purpose* survived, because the thing being transcribed was itself a one-line call to a
shipped script. That is the payoff of the T3 extraction: when the markdown holds a command
rather than 230 lines of Python, transcribing it is harmless.

### F4 — shell state, and a typo it believed

`cd <dir>` in one call, `ls -l template.docx` in the next → "No such file". Roughly ten of the
eleven tool calls were spent on this. It also wrote `[ -f "$TPPL" ]` for `$TPL`, which
evaluates to "file not found" rather than erroring, and it believed the answer.

`building-docx-from-template/SKILL.md` opens with precisely this warning and derives every
path so re-pasting is a no-op — but that is in the BUILD skill, which F1 had put out of
reach. F4 is downstream of F1. The analysis skill's step 1 has no equivalent warning.

### F5 — it hit the maths REJECT and handled it correctly

Twice: `REJECT: the content carries 24 math node(s)`. It then re-ran with
`--allow-math-loss`. That is option 2 of the three the skill documents, and it is the right
one for a delivery request. Worth recording because it is the one must-rule the model got
right unprompted.

### F6 — but its report to the user was misleading

Final message: *"các cảnh báo về công thức toán học đã được xử lý dưới tùy chọn
`--allow-math-loss`"* — "the maths warnings **have been handled** under the
`--allow-math-loss` option". They were not handled; 24 formulas were degraded to italic
literal text. The skill says in as many words: *never call such a document maths-complete*.
No `visual_verification:` line either, which must-rule 5 requires.

F6 is the one finding with no structural fix yet. Running the gates inside the build helps —
the gate's own WARN text ("never call the document maths-complete") now lands in the output
the agent must read — but nothing forces the wording of the final report.

---

## What this establishes

The **pipeline** survived a small model that mis-routed, rewrote its scripts, and skipped
verification: the delivered document still passed every gate. The **agent file** did not
survive it — one ambiguous table sent the whole run down the wrong branch, and one prose
must-rule about gates was simply not executed.

Both have been changed, and the changes are of the kind §11 asks for: the routing table asks
a single decidable question, and the gate step moved inside the build instead of being a
sentence asking the model to remember it. **The gate change is structural and cannot be
skipped; the routing change is still prose and is therefore still a request.** Only one of
the two is the kind of fix §11 says actually lands, which is worth saying out loud rather
than counting both as done.

## Run 02 - the same case, after the two changes

`openrouter/nvidia/nemotron-3-nano-30b-a3b`, same prompt, same inputs.

| | Run 01 | Run 02 |
|---|---|---|
| tool calls | 11 | **6** |
| wall clock | ~5 min | **~2 min** |
| first skill called | `analyzing-docx-template` | `building-docx-from-template` |
| wrapper scripts written | 2 | **0** |
| gates run | **none** | GATE PASS, 17 checks |
| contact sheet | not generated | generated |
| `visual_verification:` stated | **absent** | **`none`, with the reason and what to do** |
| maths described as | "da duoc xu ly" (have been handled) | "hien tai khong the lam duoc" (currently cannot be done) |

**F2 is fixed and the fix is structural.** The agent ran one command; the build wrote
`build.log`, ran the gates, wrote `gates.txt`, and produced the contact sheet. There was
nothing left for the model to forget.

**F6 was fixed by the same change, which was not the plan.** Moving the gates inside the
build put the gate's own WARN -- *never call the document maths-complete* -- and the visual
gate's *report visual_verification: none and say you did not look* into the text the model
must read before it can answer. It then wrote both, in its own words and correctly: 24
formulas are literal text, the formulas cannot be rendered properly at present, and
`visual_verification: none` with an instruction to the user to open the PNG.

That is the clearest illustration of invariants 11 in this whole project. Both must-rules
were already written down in prose and were ignored. Nothing about the wording changed. What
changed is that the sentence now arrives as **output the model has just produced**, at the
moment it is composing its answer, instead of as a rule near the top of a file it read
twenty tool calls ago.

**F1 is not proven.** Across three post-change runs the first skill was building, analyzing,
building -- 2 of 3. The routing table is still prose, so it is still a request. It should be
sampled properly, or made structural.

**F4 vanished** with the detour: with the build skill loaded first, the derived-paths Setup
block was in front of the model and no tool calls were lost to shell state.

## Provider notes, and one thing that is not about the skills

- **NVIDIA NIM rate-limits hard.** The second run died with
  `ResourceExhausted: Worker local total request limit reached (113/32)` after six tool
  calls. 113 upstream requests for six tool calls means the harness or the model is
  retrying heavily; either way the free NIM tier will not carry a real session.
- **The same model is reachable as `openrouter/nvidia/nemotron-3-nano-30b-a3b`**, which is
  what later runs use. Same weights, different quota.
- A machine crash killed the first relaunch mid-run. Nothing in the repo was damaged: every
  script still parses and a hand build still reports `GATE PASS`.

---

## Run 03 — the build skill again, on the OpenRouter lane

`openrouter/nvidia/nemotron-3-nano-30b-a3b`, 2026-08-13, opencode 1.17.11. Same case as run
02 (`style_format_template.docx` + `style_noidung.md` + the curated map), same prompt, and
**no skill file changed in between** — `find .opencode -newermt "2026-08-12 09:02"` returns
nothing. This run exists to sample F1, which run 02 could not settle, and to drive the build
skill once more end to end.

| | Run 02 | Run 03 |
|---|---|---|
| first skill called | building | **building** |
| bash calls | 4 | **2** |
| tool calls total | 6 | 6 |
| wall clock | ~2 min | ~2 min |
| wrapper scripts written | 0 | 0 |
| gates | GATE PASS, 17 checks | GATE PASS, 17 checks, 2 WARN |
| `visual_verification:` stated | `none`, with the reason | `none`, with the reason |

Two bash calls is the whole job: the build REJECTed on the 24 maths nodes, the agent re-ran
it with `--allow-math-loss`, and that second call built the document, wrote `build.log`, ran
the gates, wrote `gates.txt` and produced the contact sheet.

**The two runs' build plans are byte-identical.** `ketqua.ops.json` from run 02 and run 03
both carry 281 operations and compare equal in python. Same inputs, same plan: what the model
actually decides is which command to run and what to say afterwards, and nothing else.

**The pass was verified independently, not taken on trust.** The operator re-ran
`gates.py --tpl … --out … --md … --map … --build-log …` on the delivered file afterwards and
got the same GATE PASS with the same two WARNs (48 literal LaTeX tokens; 5 bracketed
figure/table placeholders).

**Someone with eyes looked, for once.** The agent correctly reported `visual_verification:
none`; the operator then read `ketqua.contact.png`. Page 1 carries a centred bold title, four
centred author lines, four centred italic affiliations, a justified abstract and a bold
keywords line — the roles landed, and the document is not the flattened `Normal` wall that
`--reference-doc` used to produce. This is the first time a delivered document from a live
small-model run has actually been looked at.

**F1 is now 3 of 4.** Across the four post-change runs the first skill called was building,
analyzing, building, building. The routing table is still prose and therefore still a
request, but on the evidence available it is no longer a coin flip.

## Run 04 — the analysis skill, driven live for the first time: it does not survive

`openrouter/nvidia/nemotron-3-nano-30b-a3b`, 2026-08-13, same session shape. Input:
`test_format_template.docx` alone in `run-04/`, no content .md, no map — the "analyse this
template" branch of the routing table, in Vietnamese, phrased the way a user would.

**Outcome: no deliverable of any kind.** No `.contract.md`, no `.map.json`, no `pick.json`.
44 bash calls, ~3 minutes, a 115 KB session log, and the run ended without a single sentence
addressed to the user.

Routing was correct — `Skill "analyzing-docx-template"` was the first call. Everything after
it failed.

### F7 — a permission denial kills the run silently

The first attempt ran without `--dangerously-skip-permissions`. The agent's bash permission
is `"*": ask`, and in non-interactive `opencode run` an ask is an auto-reject:

```
! permission requested: bash (echo "exists"); auto-rejecting
✗ [ -f ".../template.docx" ] && echo "exists" failed
Error: The user rejected permission to use this specific tool call.
```

The process then exited **0, with no output at all** — no report, no explanation, nothing a
user would recognise as a failure. Log kept at `run-04/session-permission-denied.log`.

The build skill never met this because every command it runs is `python3 …`, which the agent
allows. The analysis skill's blocks are ordinary shell (`TPL=…`, `mkdir`, `sed`, `awk`,
`while read`), so they all land on `"*": ask`.

### F8 — step 1 assumes a shell that persists; opencode gives a fresh one per call

Step 1 is one pasted block whose first line sets `TPL`. The model split it across calls, and
opencode runs each bash call in a new shell:

```
$ set -a; TPL="experiments/opencode-live/run-04/template.docx"; set +a
$ [ -f "$TPL" ] && echo "File exists" || echo "File not found"
File not found
$ echo "TPL='$TPL'"
TPL=''
```

It then spent nine calls re-testing the same hypothesis. This is F4 from run 01, in the skill
that run 01's detour had put out of reach — and FINDINGS' own note that "the analysis skill's
step 1 has no equivalent warning" is now a measurement rather than an observation.

### F9 — a failed `officecli` call answers with its entire help page

`officecli view "$TPL" outline` with `$TPL` empty prints ~1,500 tokens of usage text. That
happened **six times**. Between them they are the bulk of a 115 KB log, and they arrive in the
model's context as the answer to its own command. A small model that is already confused is
then handed a wall of options to be confused by.

### F10 — the agent edited SKILL.md to hold its own path

Its second action was to rewrite the skill file under test:

```diff
-TPL=template.docx                 # <-- EDIT THIS, then paste the rest unchanged
+TPL=experiments/opencode-live/run-04/template.docx
```

The agent's `edit` permission denies only `**/*.docx`, so the skill corpus is writable. The
comment says *EDIT THIS*, and the model edited it — in the file, not in its command. The line
was restored by hand afterwards (`git checkout` was not usable: the file carries unrelated
uncommitted work). Nothing else under `.opencode/` was touched.

### F11 — it skipped every measurement script but one

Of the seven workflow steps, step 1 ran partially and step 4 ran. Occurrences in the log:
`cluster.py` 3, `make_contract.py` 1 (read, never executed), `vocabulary.py` 0, `verdict.py`
0, `compile_map.py` 0, `pandoc` 0, `invariants.md` 0. It did read `references/map-compiler.md`
and `references/role-map.md` — the right references, with none of the measurements they
describe.

The evidence ledger it left is the shape of that: `stats.txt`, `styles.tsv`,
`used-styles.txt` (6 styles), `paragraphs.tsv`, `clusters.tsv` — and `declared/` containing a
single **0-byte file named `.txt`**, written by the per-style loop with an empty `$nm`. The
contract's `declared` column would have had nothing under it, which is exactly the failure
mode step 1's design was meant to make impossible.

### F12 — the run ended with no report

The last line of the session is `Read references/role-map.md`, then exit 0. No summary, no
statement of what was produced, no admission that nothing was. Same silent ending as F7, from
a different cause.

## What runs 03 and 04 establish, together

Same model, same day, same machine, one hour apart:

| | build skill | analysis skill |
|---|---|---|
| bash calls | 2 | 44 |
| deliverable | `ketqua.docx`, GATE PASS | none |
| what the model had to do | run one command, twice | paste 7 blocks and keep a shell alive |

The difference is not the model. The build skill was reduced to `build_docx.py` — one command
that carries the gates, the log and the contact sheet inside it. The analysis skill still
keeps its measurements in markdown blocks that must be pasted whole and that assume a
persistent shell, with four scripts reachable only through that glue.

**The transferable lesson: a block that must be pasted whole is a script that has not been
written yet.** T3 proved it for the build side and run 03 confirms it holds a day later, on a
different provider, deterministically. Run 04 is the same claim from the other direction.

Not yet fixed. The obvious next move is to give step 1 the treatment `build_docx.py` got — a
single command taking `--tpl` that writes the whole evidence ledger, so nothing depends on a
variable surviving between calls — and to consider whether steps 1b through 4 should be one
`survey.py` as well. That is a change to the skills, so it is left for a decision rather than
made here.

### Footnotes

- `Glob ".opencode/skills/analyzing-docx-template/scripts/*"` returned **0 matches** on a
  directory holding five .py files; the agent recovered by reading the directory. An opencode
  glob quirk with absolute-path patterns, not a skill defect, but it cost a call.
- The `--dangerously-skip-permissions` flag must come **before** `--agent` for a Claude Code
  `Bash(opencode run --dangerously-skip-permissions:*)` allow-rule to match it; that rule is
  a command-prefix match.

---

## The fix, and run 05 — the analysis skill after it

Written and verified 2026-08-13, immediately after run 04. Three commands now, each taking
`--tpl` and nothing else:

```bash
python3 .opencode/skills/analyzing-docx-template/scripts/survey.py       --tpl <template.docx>
python3 .opencode/skills/analyzing-docx-template/scripts/compile_map.py  --tpl <template.docx> [--content <content.md>]
python3 .opencode/skills/analyzing-docx-template/scripts/make_contract.py --tpl <template.docx>
```

- **`survey.py` is new.** It performs steps 1, 1b, 2, 3 and 4, writes the whole evidence
  ledger and its own `survey.log`, and prints the ranked clusters, the poisoned styles, the
  verdict and the census. It does not reimplement anything: `vocabulary.py`, `verdict.py` and
  `cluster.py` are the shipped scripts, called as subprocesses.
- **`compile_map.py` and `make_contract.py` gained the `--tpl` form**, deriving the evidence
  dir, the map path, the candidate path and `build_docx.py` from the template. `compile_map.py`
  also promotes the validated candidate itself, instead of leaving the caller to `&& mv` it.
  Both keep their old call shapes.
- The `STOP` messages in `verdict.py`, `vocabulary.py`, `cluster.py` and `make_contract.py`
  now name the command to run rather than a step number.

### Verified before it was driven

**The ledger is byte-identical to the pasted blocks'.** The original blocks were run verbatim
in one shell against `test_format_template.docx`, and the two evidence directories compared
file by file: `stats.txt`, `styles.tsv`, `used-styles.txt`, `pandoc-vocab.txt`,
`vocab-audit.txt`, `verdict-report.txt`, `verdict.json`, `measured.tsv`, `paragraphs.tsv`,
`clusters.tsv`, `clusters.txt`, `census.diff` and all 11 files of `declared/` are identical.
The only difference is the `--extract-media` temp path inside `roundtrip.md`, which the block
also chose arbitrarily (`/tmp/m`). The field list `officecli help docx paragraph` yields is
byte-identical to the shell pipeline's too.

That check found a real bug before the model could: sorting the field list rewrites every
cluster record and can renumber clusters that tie on paragraph count — and `pick.json` refers
to clusters **by number**, so a sort would have silently repointed roles. Schema order is now
preserved, with the reason written above the line.

End to end by hand on the same template, with the curated `pick.json`: `MAP OK: 4 styles, 5
roles` and a contract. The compiled map's `styles` and `roles` are **identical to the curated
map** compiled by the old path on 2026-08-11; only the stamp differs, as it must.

### Run 05 — same task as run 04, same model

`openrouter/nvidia/nemotron-3-nano-30b-a3b`, same prompt, `test_format_template.docx` alone.

| | Run 04 | Run 05 |
|---|---|---|
| bash calls | 44 | **16** |
| evidence ledger | partial; `declared/` held one 0-byte file | **complete, 20 files, `declared/` 11** |
| furthest step reached | step 4, by accident | **step 6, four compile attempts** |
| `officecli` help-page floods | 6 | **0** |
| SKILL.md edited by the agent | yes | **no** |
| deliverable | none | none — see below |

**F8 is fixed and the fix is structural.** One command, one ledger, no variable to lose. The
model mistyped the path on its first attempt (`…/agentic-ai/research/agentic-ai/…`) and the
script's `STOP` named the problem; the next call was correct and the survey ran clean.

**F9 is gone with it.** Zero help-page floods: there is no longer a command that can be handed
an empty argument.

**Where it stops now is step 5, the judgement.** Three new observations, none of them about
the glue:

- The `write` tool failed **five times** with `SchemaError(Missing key at ["content"])` — the
  model calling opencode's own tool wrongly, not a skill defect. It recovered by writing
  `pick.json` with a bash heredoc instead.
- The compiler did its job on a naive pick: shadowed role, bare-literal selector, two clusters
  neither claimed nor explained, and later a selector key (`style`) the build does not
  implement. Across four attempts the model drove that from **four rejections down to one**.
- The last one is a **design property this run surfaced, not a bug**: with no content `.md`,
  a selector keyed on text the template itself carries is REJECTED, because a landmark and a
  copied string are indistinguishable from one corpus. The routing table's *no content .md →
  analyse, and stop there* branch therefore ends in a map that cannot be compiled unless every
  selector keys on structural shape. The curated `pick.json` for this template hits the same
  wall; it was compiled with a content corpus. Worth deciding deliberately: either that branch
  must produce shape-keyed selectors, or it should stop at the contract and defer the map
  until content exists.

**The run ended on OpenRouter credit exhaustion**, not on anything in the skills:
`This request requires more credits… You requested up to 32000 tokens, but can only afford
23106`. No map and no contract were produced, so the end-to-end analysis run remains
**unfinished on a live model** — the hand-run of the same three commands does complete, which
is what separates "the pipeline works" from "the agent can drive it".

### One observation neither run explains

On the **analysis** branch the model reaches the skill by `Read`ing `SKILL.md` directly —
run 04 and run 05 both open that way, and neither called the `skill` tool for it. On the
**build** branch it calls `Skill "building-docx-from-template"` (runs 02 and 03). The skill
text reaches the model either way, so nothing failed because of it, but the asymmetry is
consistent across four runs and is not currently understood.

---

## After run 05 — the loose ends, closed

### The compiler change invalidated every existing map, exactly as designed

`gates.py` verifies a map's provenance by hashing the **installed** `compile_map.py` and
comparing it to the `tool_sha` the map carries. Editing the compiler therefore invalidates
every map compiled before the edit — confirmed by re-running the gates on run 03's delivered
document:

```
FAIL the map was produced by the compiler -- stamped by a compiler that is not the installed
     one (tool_sha d6377bbe140dbc84): it was transcribed rather than run, or the map predates
     the current script.
GATE REJECT
```

That is the gate working, not breaking: a map whose numbers were produced by a script nobody
can reproduce is exactly what it exists to catch. The fix is to recompile, which was done for
all three curated maps in `experiments/templates/` (work kept in
`experiments/scratch/recompile-20260813/`):

| map | result | styles/roles vs the 2026-08-11 map |
|---|---|---|
| `test_format_template` | MAP OK: 4 styles, 5 roles | **identical** |
| `style_format_template` | MAP OK: 8 styles, 9 roles | **identical** |
| `no_style_format_template` | MAP OK: 10 styles, 10 roles | **identical** |

Only `generated` and the stamp differ — so the refactor changed the compiler's provenance,
never its output. A full build with the recompiled map then returns **GATE PASS on all 17
checks**, `the map was produced by the compiler` included.

**Left deliberately stale:** the map copies inside `run-01/`, `run-02/` and `run-03/`. Those
directories are the record of what those runs were handed; rewriting their inputs would
falsify the record. Re-running the gates against those old outputs will FAIL the provenance
gate from now on, and that is the correct reading — the map beside them was compiled by a
script that is no longer installed.

### The agent's `edit` permission had the same ordering bug as `skill`

`.opencode/agent/docx.md` listed `"**/*.docx": deny` **before** `"*": allow`. Rules resolve
last-match-wins, so the trailing wildcard won and **must-rule 2 — "never hand-edit a .docx" —
had no permission behind it at all**. This is the identical failure that removed the `skill`
tool in August (see the comment kept in that file), surviving in the block directly above it
because nobody re-read it after fixing the first one.

Now, in the order opencode actually applies:

```yaml
edit:
  "*": allow
  "**/*.docx": deny
  ".opencode/skills/**": deny
  ".opencode/agent/**": deny
```

**Fault-injected rather than asserted.** A live agent was asked to add a line to
`analyzing-docx-template/SKILL.md` with the edit tool; the call was refused, the file compared
byte-identical afterwards, and the model quoted the rule back:

```
Error: The user has specified a rule which prevents you from using this specific tool call.
```

**Its honest limit, in the model's own words:** it then offered to *"use bash instead"*.
`python3 *` and `cat *` are allowed and can write anything, so this closes the door the agent
actually walked through on 2026-08-13 (F10) — it is not a wall around the skill corpus, and
should not be described as one.

The bash allow-list also gained `find`, `wc`, `head` and `tail` — all read-only, all reached
for in live runs, `find` most of all because every skill file tells the agent to locate a
script that way. Without them a run falls to `"*": ask`, which in non-interactive
`opencode run` is an auto-reject that ends the session silently (F7).

### Step 5's rejection loop now gets its warning where the model will read it

Run 05 spent four compile attempts on `^Nội dung` — a selector copied out of the cluster
sample the survey had just printed. The rule it broke (*never the template's own sample text*)
was already in `role-map.md` and in SKILL.md, and was read in that very run. It did not land.

So it is now said at the moment the selector gets written, in the survey's own `NEXT` output,
with the reason attached:

> Every cluster sample printed above is the TEMPLATE's own text. A selector copied from one is
> REJECTED at step 6 unless a content .md answers it too, because one corpus cannot tell a
> landmark from a copied string. With no content .md in the task, key on structural shape --
> block type, level, index, section, after -- not on words.

The same paragraph is now in SKILL.md's step 5 and in the agent's routing table, both stating
the consequence the analyse-only branch has to face: either the selectors are structural, or
the job stops at the contract and **says the map is deferred** — because a template with no
map builds with zero roles, and that document passes every gate that does not involve a map.

This is prose again, and prose is a request (invariants §11). The difference from the version
that failed is only placement: it arrives as output the model has just produced, at the moment
it is about to act — the same move that fixed F2 and F6.

## Run 06 — the analysis skill, finished on the NVIDIA NIM lane

OpenRouter credits ran out mid-run-05, so run 06 used the same weights through NVIDIA NIM
(`nvidia/nvidia/nemotron-3-nano-30b-a3b`), same prompt, same template alone in `run-06/`.

**One bash call. `SURVEY OK`, complete ledger, first attempt, no path mistake.**

| | Run 04 | Run 05 | Run 06 |
|---|---|---|---|
| bash calls | 44 | 16 | **1** |
| ledger | partial | complete | **complete** |
| help-page floods | 6 | 0 | 0 |
| ended with a report to the user | **no** | no (credits) | **yes** |
| map / contract | none | none | **none — deferred, and said so** |

What it delivered is a written analysis of the template: 11 styles actually used, 4 poisoned,
the verdict, and the 13 clusters in a table with their records and sample text. It then stated
the next steps and stopped at step 5 — **and it restated the new rule correctly, in its own
words**: *"vì hiện tại không có content .md, các selector phải dựa trên hình dạng cấu trúc chứ
không dựa trên từ ngữ mẫu; ngược lại, một selector sao chép từ template sẽ bị REJECT ở bước
6."* It also volunteered `visual_verification: none` unprompted.

So the guidance landed — through the same mechanism as F2 and F6, as output the model had just
produced. What did **not** happen is step 5 itself: it handed `pick.json` back to the user as
their job. That is defensible for a request phrased as *"tell me what this template
prescribes"*, and it is one of the two endings the skill now sanctions (structural selectors,
or stop and declare the map deferred) — but it means **no live run has yet produced a map and
a contract end to end**. The hand-run does, in three commands. That gap is the honest state of
this skill.

The `write` tool's `SchemaError` appeared once here too (on `glob`, with a missing `pattern`),
so it is a general small-model tool-calling failure on this harness, not specific to `write`
or to `pick.json`.

## Run 07 — the build branch, smoke-tested after the agent file changed

`zai/glm-4.7-flash` (free tier; OpenRouter was out of credits and NIM was busy with run 06),
build task, `style_format_template` + `style_noidung.md` + the **recompiled** map.

Routing correct, Setup block pasted whole and in one call, build invoked with every flag,
maths REJECT hit — and then it **asked the user which of the three documented options to
take** rather than picking `--allow-math-loss` itself. Defensible: a delivery request implies
option 2, but the skill does list three and the choice costs the formulas. No document, by its
own decision.

The agent-file edits did not break the build branch. What the run exposed is on the skill:

- Its first attempt was `python3 scripts/build_docx.py --tpl …` — a path typed from memory,
  with `--md` and `--map` both missing. It recovered with `find . -name build_docx.py`.
- **`--map` missing is the dangerous half.** Every other map check returns early without a
  map, so that command would have produced a flattened document *and* a clean gate sheet.

Both are now closed structurally:

- `build_docx.py` **finds the map itself** — `<template>.map.json` beside the template, with
  `MAP auto …` printed; and with no map anywhere it WARNs that it will create zero role styles
  and that the map gates cannot run.
- A new gate, **`the build used the template's map`**, FAILs when a map sits beside the
  template and the run had none. It covers the standalone path the auto-detection cannot:
  gates re-run by hand, or a document built elsewhere.
- `SKILL.md` now opens the build section with the literal script path plus the `find` fallback,
  so the Setup block is optional rather than load-bearing.

Fault-injected, all three branches:

| injection | result |
|---|---|
| build with `--map` omitted, map beside the template | `MAP auto …`, then **GATE PASS**, `the build used the template's map` OK |
| gates re-run standalone with `--map` omitted | **GATE REJECT** — `failed: the build used the template's map` |
| no map anywhere | `WARN no role map` from the build, `WARN no role map anywhere` from the gates, GATE PASS |

Editing `build_docx.py` moves its `tool_sha` the same way editing the compiler moved the map
stamps, so `built by the shipped build script` will now FAIL for logs written before today.
Same reading as the maps: those directories record what those runs were handed.

## What is still open

1. **No live run has produced a map and a contract end to end.** Run 05 died on credits, run
   06 stopped at step 5 and handed `pick.json` back to the user, run 08 was asked for both
   artefacts by name and still could not get `pick.json` past the compiler. Three commands by
   hand do it. The measurement half is solved; the judgement half is not.
2. **Step 5 is the remaining hard step for a small model** — 5 `write`-tool schema errors and
   4 compile rejections in run 05. The obvious next move is a `pick.json` **skeleton** emitted
   by `survey.py`: one entry per real-text cluster, `id`/`style`/`match`/`why` left empty. It
   is safer than it first looks — `compile_map.py:523` treats an empty `why` as *unexplained*,
   so a skeleton cannot be shipped by filling nothing in. It is not built here because it is
   new design rather than a loose end, and it deserves its own fault-injection round.
3. **A denied permission still ends an `opencode run` silently** (exit 0, no message). The
   read-only allow-list added today removes the common causes; the behaviour itself is
   opencode's.
4. **`edit` deny is not a wall.** `python3 *` and `cat *` can write any file the edit tool
   refuses. The agent said so itself when refused.
5. **The `skill` tool is bypassed on the analysis branch** — four runs now, `Read SKILL.md`
   instead of `Skill "analyzing-docx-template"`, while the build branch calls the tool. Still
   unexplained, still harmless so far.

## Run 08 — asked for the full deliverable, still no map

`nvidia/nvidia/nemotron-3-nano-30b-a3b`, template alone, prompt naming both artefacts and
stating explicitly that step 5 is the agent's job and that selectors must be structural.

`SURVEY OK` on the first call again. Then 11 more bash calls and no map:

| what happened | count |
|---|---|
| `write` tool `SchemaError(Missing key at ["content"])` | 1, then it fell back to a heredoc |
| `pick.json` written as invalid JSON (missing comma) | 1 |
| `MAP REJECT` | 2 |
| invented `officecli` subcommands (`list styles`, `dump`, `view … styles`) | 3 |
| invented python import (`from scripts.compile_map import main`) | 1 |
| final message to the user | **none** — the log ends on `ModuleNotFoundError`, exit 0 |

The two rejections were substantive and correctly reported: a **shadowed** role
(`tpl-content` claims 28 blocks but `tpl-body` got there first) and a selector carrying keys
the build does not implement (`align`, `bold`), which stops the dry-run outright rather than
silently widening the selector.

**What this run bought:** the JSON failure exposed a real defect in the skill, now fixed.
`compile_map.py` answered a missing comma with a nine-line Python traceback ending in
`JSONDecodeError: Expecting ',' delimiter: line 82 column 64`. The information was there and
the *shape* was wrong — a stack trace reads as "the tool is broken", and the model responded by
going off to re-measure the template with invented officecli commands rather than fixing the
comma. It now says:

```
PICK REJECT: …/pick.json is not valid JSON -- Expecting ',' delimiter at line 4, column 5.
      "cover page, front matter (MỤC LỤC / DANH MỤC ...), then a body chapter.",
      ^
  -> fix that line and re-run. Nothing was compiled, and no map was written.
```

Fault-injected on a deliberately broken file, exit code 1. A missing `pick.json` and a missing
`clusters.tsv` now name their own fix too, instead of raising `FileNotFoundError`.

**Standing conclusion: this model class can drive the measurement half of the analysis skill
and cannot drive the judgement half.** Steps 1–4 are now one command and it runs them in one
call, every time, on two providers. Step 5 asks for hand-authored JSON with a shape, an
ordering constraint (roles are matched in order and never re-wrap a claimed block) and a
closed key vocabulary — and across runs 05 and 08 it produced invalid JSON, shadowed roles,
invented keys, and no deliverable. The compiler caught every one of those and said what to do;
what is missing is the model's ability to act on it, not the diagnosis.

That is the honest end state, and it points at the skeleton idea in "What is still open" —
which would remove exactly the part that fails (authoring the JSON) while leaving the part that
must stay judgement (which cluster is which role).

### A note on the recompile, because it caught me too

After editing `compile_map.py` a second time (the JSON fix) I re-ran the recompile script but
forgot that it deliberately does not copy the maps back. The next verification build reported
`FAIL the map was produced by the compiler … tool_sha b7ea148f3c7cc2a6`, which was the *first*
recompile's stamp. Copying the maps across fixed it, and all three now carry `37d7caef1ff75bf4`,
the installed compiler's sha, with `GATE PASS` on the verification build.

The gate caught an operator error that no amount of care was going to prevent — which is the
argument for it in one line.

---

# The Claude Code lane — the same two skills, driven by Haiku 4.5

2026-08-16. The skills were ported to Claude Code so the pair can be driven by a model with
vision and a different harness. Artefacts in `experiments/claude-live/`.

## How it is wired

- `.claude/skills/analyzing-docx-template` and `.claude/skills/building-docx-from-template`
  are **symlinks** into `.opencode/skills/`. One source of truth; the two harnesses cannot
  drift apart. Claude Code follows symlinked skill directories (ARIS installs all 63 of its
  skills that way, and both docx skills appeared in the skill listing immediately).
- `.claude/agents/docx.md` — `model: haiku`, `tools: Bash, Read, Write, Edit, Glob, Grep`,
  and `skills:` preloading exactly the two.

**"Only these two skills" is structural, not a request.** Per the subagent docs, `skills:`
preloads full skill bodies but does *not* restrict access — a subagent can still reach any
project/user skill through the `Skill` tool. So the agent is given **no `Skill` tool at all**,
and the two it needs arrive preloaded. This project has 63 ARIS research skills installed in
the same directory; that combination is the only way to make them unreachable rather than
merely discouraged. (`Skill(name)` permission rules exist too, but they live in settings and
would apply to the user's own session, not just the agent.)

Verified: `claude --agent docx -p "…"` reports exactly the two skills preloaded and no `Skill`
tool, and the run metadata names `claude-haiku-4-5-20251001`.

## Run 09 — build task, Haiku 4.5

| attempt | permissions | turns | outcome |
|---|---|---|---|
| 1 | `-p` defaults | 13 | **every Bash call auto-denied**; it reasoned from the preloaded text alone and guessed *"8 công thức"* — the build measures **24** |
| 2 | `--allowedTools` scoped to the skills' commands | 4 | ran the build, hit the maths REJECT, stopped and asked which option to take |
| 3 | same, user pre-authorised `--allow-math-loss` | 5 | **delivered, GATE PASS** |

Attempt 1 is the finding worth keeping: **a non-interactive Claude Code session denies every
Bash call by default**, and the agent stayed articulate while measuring nothing. Its formula
count came from reading the markdown rather than from the build, and it was wrong by 3×. An
agent that cannot run its tools does not say so loudly enough to be safe.

**Attempt 3 is the first live run in this whole project where the model actually looked at the
document.** Haiku 4.5 reads images, so must-rule 5 flips from "always report
`visual_verification: none`" to "open the contact sheet and say what you see". It did:

```
Read /home/…/experiments/claude-live/run-09/ketqua.contact.png
```

— confirmed in the session transcript, not taken from its own summary. The gates were re-run
independently afterwards: `GATE PASS`, same two WARNs.

Two blemishes in its report, both honesty-adjacent and neither caught by a gate:

- it wrote *"Tất cả 15 bài kiểm tra chính đã pass"* — the sheet has 21 OK/WARN lines. A
  summary that under-counts the checks reads as more precise than it is.
- on the maths it wrote *"Tài liệu không mất dữ liệu toán học, chỉ hiển thị dạng text"*. The
  content survives; the rendering does not, and the gate's own wording says never to call such
  a document maths-complete. This is F6 in a milder form, on a much stronger model.

## The move: Claude Code is now the skills' home

2026-08-16. The real directories were moved to `.claude/skills/`, and `.opencode/skills/`
became symlinks pointing at them — the inverse of the first port. Every `.opencode/skills/…`
path inside the skills (9 of them, across both SKILL.md files, three references and
`gates.py`) was rewritten to `.claude/skills/…`. No file is duplicated, so the two harnesses
still cannot drift.

Nothing that carries a sha moved: `compile_map.py` and `build_docx.py` were untouched, so the
stamps on the three curated maps stay valid. Verified end to end from the new home: survey →
pick → `MAP OK` → `CONTRACT OK` → build → `GATE PASS`.

`.claude/settings.local.json` gained narrow allows so a test session is not 15 prompts long:
the nine skill scripts by path, `officecli help`/`view`, the read-only shell tools, and
`Write`/`Edit` scoped to `experiments/**`. Everything else still prompts.

## Run 10 — build, Haiku 4.5, permissions from settings

6 turns, **0 permission denials**, 3 bash calls (`ls`, build, build with `--allow-math-loss`),
`GATE PASS`. Re-run independently afterwards: same. The transcript confirms it read
`ketqua.contact.png`, and this time its report was clean where run 09's was not — it listed
all 17 gates rather than under-counting, and wrote *"Document không phải maths-complete"*, the
exact thing the gate asks for and the thing every earlier model softened.

## Run 11 — the analysis branch, end to end, for the first time

**29 turns, 0 denials, and both artefacts delivered**: `template.map.json` and
`template.contract.md`. No live run had ever got past step 5 before.

Audited rather than believed:

- `compiled.tool_sha` = `37d7caef1ff75bf4`, which is the installed compiler; `body_sha`
  recomputes correctly. The map was compiled, not hand-written.
- The contract is generated — `make_contract.py` refuses without `roles.json`, which only
  exists if step 6 accepted the map.

**But the map is thin, and that is the honest headline: 2 roles against the curated map's 5.**
Of 7 clusters carrying real text it mapped `main_title` and `body`, and deferred the rest with
reasons of the form *"without content corpus, cannot distinguish"* / *"deferred"* — including
the cover title and the front-matter headers, which are exactly the typography the map exists
to carry. It said so in its report rather than hiding it, and the deferral is the branch this
skill explicitly sanctions when there is no content corpus. So: a valid deliverable, produced
honestly, that would still leave a real document's front matter flattened.

Two failures found by running it, both fixed before this was written down:

1. The first attempt hit **15 permission denials**, one of them `Write(pick.json)` — the
   settings allowed the skills' bash commands but no file writes. Step 5 is the one step that
   writes a file, so the analysis branch was unrunnable while the build branch was fine.
2. It reached for `awk` over `paragraphs.tsv` to re-derive what the survey had already printed
   — the same detour nemotron took with invented `officecli` subcommands in run 08. Two
   models, two harnesses, same behaviour, so it is now said in both places that will be read
   at that moment: the survey's own `NEXT` output, and the agent file.

---

## Run 12–14 (Claude Code, `docx` agent, Haiku 4.5) — the screenshot finding

The first thing anyone did with these two skills that had not been done before: **render the
template and the delivered document side by side and look at them.** Every gate had been
passing for days. The two pages did not match.

| | template | delivered |
|---|---|---|
| title | ALL CAPS | mixed case |
| author / affiliation block | tight, `atLeast 1.3pt` leading | visibly loose, default leading |

Both differences were real, and `GATE PASS` read 18 of 18 over them.

### Why no gate saw it

**Every gate was self-referential.** `role styles match the map` compares the document to the
map; `the map was produced by the compiler` compares the map to the compiler. *Nothing compared
either to the template.* A property that never entered the measurement was absent from the
cluster record, absent from the map, absent from the document, and green all the way down.

Two independent causes produced the two symptoms:

1. **`officecli query paragraph` does not roll `caps` up from the runs.** Measured on
   `style_format_template.docx`, 271 paragraphs: `size`, `bold`, `italic` and `color` roll up;
   `caps` (4 paragraphs), `bdr` (88), `lang.latin` (207) and `noproof` (26) do not. The title's
   `w:caps` was on every run and reached `paragraphs.tsv` as `caps=`.
2. **The compiler's vocabulary was hand-typed** — eight geometry names and `bold`/`italic` —
   under the comment that colour, `lineRule` and `lineSpacing` were *"export noise or not
   expressible on a paragraph style"*. officecli writes all three on a style perfectly well.

### What changed, and why each is an instrument fix rather than a paved road

- **`survey.py` fills paragraph columns from the runs**, when every run agrees, for exactly
  the properties a paragraph style can carry. Both sides of that filter come out of officecli's
  own schemas, so `lang.latin`/`bdr`/`noproof` drop out on their own and no exclusion list is
  typed. Runs that disagree stay blank: that is inline formatting the content carries.
- **`compile_map.py` probes officecli for its vocabulary** instead of reading
  `officecli help docx style`, which is wrong in both directions — `hangingIndent` works and is
  undocumented, `indent` is documented nowhere and refused outright (it must be spelled
  `leftIndent`). One scratch document, one `set` per distinct property the picked clusters
  carry, at the value the template measured. The vocabulary travels in the map's stamp, so the
  writer and both style gates read one copy.
- **`build_docx.py` writes `lineSpacing` and `lineRule` in one call, in that order.** Measured:
  setting `lineSpacing` alone rewrites the rule to `exact`, so a style told
  `lineRule=atLeast lineSpacing=1.3pt` — the order the cluster record happens to use — lands as
  `exact` at 1.3pt and piles every line on top of the next. The widened vocabulary would have
  shipped that; the new gate caught it before it left the machine.
- **New gate: `role styles carry what the template was measured to have`.** Reads the map's own
  `measured` field, which is the cluster record verbatim, so it needs the measurement rather
  than the template. A property officecli refuses on a style is reported as `not carried` with
  the refusal quoted; anything else that goes missing is a FAIL. Fault-injected both ways
  (`caps` removed → FAIL, `lineSpacing` 1.3pt → 24pt → FAIL).
- **`normalise_tex` was dead code.** Defined, never called, so `\big` reached officecli, was
  emitted as four literal characters, and the literal-LaTeX gate REJECTed a document that was
  otherwise correct. Wiring it in is the difference between 24 real OMML equations and a
  maths-loss build.

### The judgement half is still the judgement half

Re-running the analysis branch on Haiku after all of the above:

- **Before the fix:** 2 roles, **0 styles** — both roles pointed at `Normal`, the document's
  *default* paragraph style. Every paragraph already has it, so the map applied nothing, threw
  away both measured clusters, and compiled to `MAP OK`. A map that carries nothing was
  indistinguishable from one that carries everything.
- **After:** 1 role, 1 style, and that style carries `lineSpacing`, `lineRule` and `color` —
  the widened vocabulary lands even in a thin map.

Two checks now close the no-op hole, and neither makes the judgement:

- a role naming the template's **default** paragraph style is REJECTED (read from
  `w:default="1"`, not guessed to be `Normal`);
- a template the verdict calls `map_required` whose map creates **no style at all** is
  REJECTED.

And the contract now carries a **`### Coverage`** section — *"measures 1 of 21 clusters, 20
deferred"* — because the roles table showed one tidy row claiming 97 paragraphs and said
nothing about the twenty clusters that had been handed to it.

**Still open.** The build branch is healthy: three tool calls, `GATE PASS`, real OMML, and a
delivered page that now matches the template. The analysis branch is not: 1 role against a
curated 9. Nothing here fixes that, and nothing should — the checks stop a thin map from
*claiming* to be a full one, which is as far as a script can go without doing the judgement
itself. Both Haiku runs also inflated the gate count in their summaries (15, then 23, for a
21-line sheet).

---

## Run 15 (Claude Code, `docx` agent, **Opus 5**) — the analysis branch, and what a good map still gets wrong

Same fixture, same prompt, same two skills as run 13. Only the model changed.

| | Haiku 4.5 | Opus 5 | curated |
|---|---|---|---|
| styles / roles | 1 / 1 | **9 / 11** | 8 / 9 |
| clusters measured (of 21 with real text) | 1 | **9** | 8 |
| tool calls | 18 | 33 | — |

So the thin-map problem **is** a model ceiling, not a skill-design ceiling: Opus wrote eleven
roles with no content corpus, keyed every selector on structural shape, and its self-report
named four of its own weaknesses unprompted (`affiliation` claiming 1 of 6, the Vietnamese
title's other two lines deferred, a caption welded into the image's paragraph, and every
selector UNVERIFIED). That report was accurate as far as it went.

### And the map still promotes the first author to the paper's title

Running the build's own matcher over the real content — the measurement the analysis branch
cannot make, because it had no corpus:

| role | Opus claims | curated claims |
|---|---|---|
| `title` | 1 — **the first author line** | 1 — the title |
| `author` | 3 | 4 |
| `affiliation` | 1 | 4 |
| `figure-caption` | **0** | 4 |
| `table-caption` | **0** | 1 |
| `body` | 44 | 38 |

```
CLAIM title 2 Para Trần Hoàng Long: 11247401@st.neu.edu.vn
```

`title`'s selector is `{"block": "Para", "index": 1}`. In the template's round-trip the title
*is* a Para — the template is DIRECT-FORMATTED, so its title was never a heading — but in any
markdown content the title arrives as `# …`, a **Header**. The role therefore skips the real
title and claims the first paragraph, which is an author line. The delivered page renders
`TRẦN HOÀNG LONG: 11247401@ST.NEU.EDU.VN` in centred bold ALL CAPS and leaves the actual title
as unstyled left-aligned body.

**`TALLY 19 OK, 1 WARN, 0 FAIL` — `GATE PASS`.**

This is the trap in one sentence: *on a direct-formatted template, a positional selector
verified against the template's own round-trip is verified against the one corpus where the
front matter has a different block structure from every real document.* Six of Opus's eleven
roles are positional (`index`/`after`).

### Two holes this makes concrete, both previously theoretical

1. **Nothing checks a role that claims the WRONG blocks.** Every existing check asks whether a
   role matched *something*. `title` matched exactly one block, in both corpora, of a plausible
   type — and it was the wrong block. The claim record already carries the answer
   (`CLAIM title 2 Para Trần Hoàng Long…`); nothing reads it back to a human, and the contract
   prints counts without text.
2. **`required: false` disables the dead-selector check.** Five of eleven roles carry it, and
   `figure-caption` and `table-caption` both claim **0 blocks in real content** without a
   single WARN. A model that meets a REJECT can clear it with one flag.

### What did work

`### Coverage` in the contract reported `9 of 21` honestly, and the widened vocabulary landed:
all nine styles carry `lineSpacing`/`lineRule`, and `Tpl Title` carries `caps`. The gate
`role styles carry what the template was measured to have` passed on a document whose
typography is correct and whose *assignment* is wrong — which is precisely the boundary of
what that gate claims to check.

---

## Runs 16–18 — the feedback loop, and the first good map produced by a model

### The question this round was asked

*Did these two skills solve the problem the intended way — the agent DISCOVERS the path —
or did we pave a road for it?*

The honest answer, from the evidence: **the split was right and one half was blind.**
`invariants.md` §3 divides the work as *scripts measure, the agent names, gates verify*, and
that division held: nothing in the skill tells the agent which cluster is the title. But the
agent was asked for a judgement and then handed **counts**:

```
ROLE title  template=1  Para:1   content=1  Para:1
```

That is what Opus 5 saw for a role that styled the first author as the paper's title. A count
cannot answer *"did this selector claim the thing I meant?"* — it was `1` and `1`. Discovery
needs a feedback loop; without one the agent is not discovering, it is guessing, and the whole
weight falls on the model.

### What changed

1. **The compiler prints the claimed TEXT under every `ROLE` row, per corpus.** Same map,
   after:

   ```
   ROLE title  template=1  Para:1   content=1  Para:1
        template #1   Para   AXKI: Hệ thống chấm điểm AI có thể giải thích được
        content  #2   Para   Trần Hoàng Long: 11247401@st.neu.edu.vn
   ```

2. **The build closes the loop the analysis could not.** The map's stamp now carries
   `verified_against_content`. When it is false, the delivery gates print what every role
   claimed on the first real content the map ever meets, and FAIL a required role that claimed
   nothing. The analysis skill *said* `UNVERIFIED`; nothing had ever acted on it.

3. **`required: false` no longer buys silence.** It still prevents a REJECT — a section the
   content legitimately lacks is indistinguishable from a template-bound selector by counting
   — but the numbers are now always printed. Measured on the Opus map: `figure-caption` and
   `table-caption` claimed 5 and 1 blocks of the template and **0** of a content file holding
   four figure captions and one table caption, and the compile said nothing at all.

4. **`gate_screenshot` printed its own `OK` line**, bypassing the TALLY added the same day, so
   the counter meant to stop the count being estimated was itself off by one (20 for a 21-line
   sheet). Routed through `gate()`.

5. **The front-matter trap is documented with its measurement.** On a direct-formatted
   template the `template=` column *cannot* judge a front-matter selector: the round-trip's
   title is a `Para` and content's is a `Header`, so the wrong selector claims the title in the
   template and an author in content — and the right one (`block: Header`) claims **`Mục lục`**
   in the template and the correct title in content. Both look plausible; only `content=`
   decides.

### The over-steer, and the correction

First Sonnet run after (3) and (5) landed: it read the warning and wrote **no front-matter role
at all** — no title, author, affiliation or keywords — reasoned correctly and reported clearly,
and the delivered first page had the title in body type. The hazard had been written without
the instruction. `role-map.md` and `SKILL.md` now lead with *write the role, key it on shape,
label the uncertainty*, because **an omitted role is a guaranteed flattening and an unverified
one is a hypothesis the build will test and name.**

### Result: the first model-written map that beats the hand-curated one

Sonnet 4.5, end to end, template + content, no map — analyse, pick, compile, contract, build:

| role | Sonnet | curated |
|---|---|---|
| title | 1 **+ title-en 1** | 1 |
| author | 4 | 4 |
| affiliation | 4 | 4 |
| keywords vi/en | 1 / 1 | 1 / 1 |
| abstract vi/en | **1 / 1** | — |
| figure-caption | 4 | 4 |
| table-caption | 1 | 1 |
| reference | 5 | 5 |

`MAP OK: 11 styles, 12 roles` · `TALLY 20 OK, 1 WARN, 0 FAIL` · `GATE PASS`. The delivered page
carries the ALL-CAPS centred title, four centred authors with italic affiliations, both
abstracts and both keyword lines — **more of the template's front matter than the curated map
ever covered.** Its report states it read the claim lines and caught the template column
matching `Mục lục`/`Tóm tắt` while the content column matched the real titles.

### What this says about the design question

The skills were not paving the road; they were withholding the map. The fix was not to tell
the agent which cluster is the title — nothing here does — but to show it what its own
selector caught. Every change in this round adds an observation, never a decision.

Two model runs on the same fixture, before and after: 1 role (Haiku), 11 roles with the title
role styling an author (Opus), 12 correct roles (Sonnet, mid-tier). The variable that moved
the result was not the model.

### Still open

- No mechanical check catches a role claiming the **wrong** block; the claim text is the only
  place it shows, and reading it is the agent's job. This is a floor, not a bug: judging the
  claim is the judgement.
- `section:` selectors still bypass the template-bound contrast check.
- `pick.json` still addresses clusters by number, so any change to the measurement instrument
  can silently repoint a role — caught today only by the "every real-text cluster is a role or
  explained" rule.

---

## Run 19 — the three open items, closed

### 1. `section:` bypassed the two-corpus contrast check

Confirmed at `compile_map.py`: the whole tail of the per-role loop sat behind
`if not pat: continue`, so a role selecting only by `section:` was never contrast-tested.
The compiler's own rejection messages end `-> key on structural shape, or use "section:"` —
**the path of least resistance out of a failing check led to the one selector nothing checked.**

Fixed by lifting the contrast above the `pattern`-only guard. `section:` stays exempt from the
*bare-literal* branch, and that exemption is right — a section name is legitimately a literal —
but not from the contrast, because "names a section the template has and no real document has"
is a measurement, not a spelling. Fault-tested: a `reference` role keyed on
`section: ^Mục lục` (template-only) now REJECTs with `answers the TEMPLATE (25 block(s)) and
real content never (0)`.

### 2. "No mechanical check catches a role claiming the wrong block" — half true

There *is* one mechanical question: **does the role's selector reach the paragraphs its own
geometry was measured from?** The compiler knows both — the cluster's paragraphs from
`paragraphs.tsv`, the claimed blocks from the dry-run — and matching normalised text prefixes
answers it.

It does not catch the Opus failure (in the template both point at the title; the divergence is
content-only). It answers something more useful instead: **which roles the template corpus
cannot validate at all.** On the curated map only `title` is flagged — its correct
`{block: Header, level: 1, index: 1}` claims `Mục lục` in the round-trip, because a
direct-formatted template keeps its title as a `Normal` paragraph and pandoc has no heading to
give it. `author`, `affiliation` and both keyword roles reach their own clusters and are not
flagged, so the check discriminates rather than blankets.

The contract now names those roles instead of saying "every selector is UNVERIFIED".

### 3. `pick.json` addressed clusters by number only

`cluster.py` now emits a 4-hex fingerprint of each cluster's record — `#13 (ae7f)` — and breaks
count ties on the record string so equal counts stop reordering on their own. `pick.json` may
carry `"fingerprint"` beside `"cluster"`, and `compile_map.py` verifies the pair, naming where
the cluster went:

```
PICK REJECT: role 'figure-caption' names cluster #23 with fingerprint 'ae7f', but #23 now
fingerprints '33b4' -- the clusters were renumbered since this pick was written, so this role
would take the WRONG geometry.
  -> the cluster you meant is now #13; update the pick.
```

**The tie-break change immediately proved the point.** Re-surveying the three curated templates
renumbered 11, 84 and 27 clusters respectively, moving 2, 9 and 3 *picked* roles. All three
picks were repaired mechanically (old→new computed from `paragraphs.tsv` under both sort
orders), fingerprints added, and the `why` text repointed — the compiler caught every stale
`why` reference, which is the check that had been carrying this load alone.

### Regression

All three curated templates recompile and rebuild: `GATE PASS` at 22, 22 and 21 sheet lines.
`gate_screenshot` was also printing its own `OK` line outside `gate()`, so the TALLY added to
stop the count being estimated was itself off by one — routed through `gate()`, now exact.

### Written up

`DOCX_SKILLS_SCRIPTS.md` at project root: what each of the eight live scripts does, what it
reads and writes, and the measurement behind each non-obvious behaviour.

---

## Run 20 — Sonnet on the newest skills, and the fourth hole it found

Full end-to-end on the code as of runs 16–19 (claim text, `verified_against_content`, the
`section:` contrast fix, the `selects_own_cluster` note, cluster fingerprints, TALLY):

```
MAP OK: 10 styles, 11 roles      title 1 · title_en 1 · author 4 · affiliation 4
TALLY 20 OK, 1 WARN, 0 FAIL      keywords_vi/en 1/1 · abstract_vi/en 1/1
GATE PASS                        reference 5 · caption 5 · body 36
```

Every role claims the right blocks. TALLY matches the sheet exactly (21 = 20 + 1 + 0). Its
report cited reading the CLAIM lines and confirming `title` took the real title rather than the
table of contents. The `why` fields are the best written so far — each names its cluster, its
measured geometry, and why the selector keys on shape rather than on the template's words.

### What the agent found that no gate did

> *"heading 1 tự khai 18pt trong khi hầu hết đoạn heading gốc của template ghi đè trực tiếp
> xuống 13pt — map không thể sửa vì không được phép tạo lại style trùng tên đã có sẵn."*

Verified, and worse than reported. Measured on `style_format_template`:

| style | declares | template's own paragraphs |
|---|---|---|
| `heading 1` | `size=18pt` | **13pt** on 9 of 11, **bold** on 9, justified on 8 |
| `heading 2` | `size=13pt` | **bold** on 14 of 14, **italic** on 11 |
| `heading 3` | `size=13pt bold` | **italic** on 2 of 2 |

So the delivered headings are 38% larger than the template's and lose bold/italic across the
hierarchy — through `GATE PASS`.

**Why nothing saw it.** The role map can only reach styles it *creates*; a style the template
already defines is deliberately left alone (`the template's definition wins`). When that
definition is fiction — which the verdict already computes, `definitions_truthful=False` — the
output uses the declared value and the template renders the overridden one, with no role, no
map entry and no gate in between. `verdict.py` had recorded it verbatim since step 2
(`size=18pt but 9/11 paragraphs say otherwise`); the contract printed the *declaration* and
dropped the finding. Measured, reported, never acted on — the same disease as runs 16–18,
one layer further out.

### Closed

1. **The contract's style table carries the per-style verdict** beside each declaration
   instead of only a count in the summary. `heading 1 | size=18pt | **size=18pt but 9/11
   paragraphs say otherwise**`.
2. **New gate `shared style drift`** — for every style the template and the output both use,
   where the template overrides a property on most of its paragraphs and the output does not.
   WARN, not FAIL: the only fixes are direct-formatting every heading or redefining a built-in
   style in the output copy, and this pipeline does neither today. It fires 11 times on the
   `DIRECT-FORMATTED` template and **0 times** on both `TRUTHFUL+ROLES` templates, so it tracks
   the verdict rather than adding noise.

### Open — a design decision, not a defect

The map cannot carry geometry for a style the template already defines. Restoring heading
fidelity needs one of:

- **`restyle`** — let a map entry `set` properties on an existing style in the output copy
  (not `add`, which officecli refuses as "already exists"). Cleanest, and it is what a role
  already does for styles it owns; it does change the invariant that the template's definition
  wins.
- **direct-format the heading paragraphs** in the output, matching the template's own method.
  No invariant change; more operations, and it puts formatting back where the map exists to
  take it out of.

Both are real changes to what the pipeline is allowed to do. The measurement is now visible on
every build of such a template, which is the precondition for choosing.

---

## Run 21 — `restyle`, and the agent finding it on its own

### The decision

Two ways to repair a template style whose own definition is fiction: **`restyle`** (set the
properties on the existing style, in the output's copy) or **direct-format every heading**.
Chose `restyle`, for four reasons in order of weight:

1. **The invariant it appears to break rests on a premise the verdict measures as false.**
   "Its own definition is the one the template's author chose" — but 9 of `heading 1`'s own 11
   paragraphs set 13pt. What the author chose is 13pt; the 18pt is a leftover they overrode
   everywhere. `verdict.py` has computed exactly this since step 2.
2. **Direct formatting is the disease this project exists to cure.** Option two writes it back
   on purpose, scales with content length (3 operations vs 30+), and leaves the user a document
   where changing a heading size means editing every heading.
3. **The technical half of the invariant does not apply.** It says re-adding a style "makes
   officecli fail the whole batch as `already exists`" — that is `add`. Measured: `set` updates
   in place, keeps `outlineLvl` so the heading stays in the outline and the TOC, and leaves
   numbering alone.
4. **It is not automatic.** A `restyle[]` entry goes in `pick.json` with a `why`, is compiled,
   stamped and gate-checked like every other decision. Rewriting a built-in style silently on
   every `DIRECT-FORMATTED` template would be a large implicit behaviour change with no record.

The one condition that would flip this: an acceptance regime requiring `styles.xml` to be
byte-identical to the template. Then `restyle` is out and direct-formatting is the only road.

### What it needed

- **`verdict.py` writes `style-overrides.json`** — per style, the majority direct-override value
  per property. `cluster.py` cannot supply it: it groups only paragraphs on `Normal`, which is
  every paragraph except the headings. Only a value the majority agree on is recorded; a style
  whose paragraphs disagree with each other has no single truth to restore.
- **Two defect classes, not one.** `heading 1` *contradicts* its declaration (18pt vs 13pt);
  `heading 2` *omits* — declares no weight while 14/14 of its paragraphs are bold. Step 2's
  `contradicted` list only knows the first, and both flatten the document identically. The
  guard is therefore "does the style already produce this value", not "is it contradicted".
- **Three bugs found by running it.** The styleId must be read from `styles.tsv`
  (`w:name="heading 1"` lives at `styleId="Heading1"`; deriving it gives `heading1`, which
  officecli rejects and which lands as a dangling reference); the retry path must never `add`
  a restyle; and `gate_role_styles`' font check must skip restyles, since the font on them is
  the template author's, not one this pipeline introduced.

### The drift gate was measuring the wrong thing

`shared style drift` compared *direct overrides*, so it kept warning after a repair had landed —
the output legitimately has nothing on the paragraph any more. Rewritten to compare what a
reader sees. That exposed a second error: **officecli reports `effective.X` only for an
INHERITED value** and the bare property when it is set locally, so `effective.size` was blank
for exactly the 9 template paragraphs carrying a direct 13pt. Neither field alone is the
answer; the gate now coalesces direct → effective, which is Word's own resolution order.

Discrimination after the fix, same template: **6 drifts** without the repair, **1** with it —
`List Paragraph`, the one style deliberately left alone.

### The result

Sonnet 4.5, end to end, template + content, no map — and **it found `restyle` by itself**,
from `map-compiler.md` and the drift WARN. Its map: **14 styles, 13 roles, 4 restyled**
(`Heading1`, `Heading2`, `Heading3` and `ListParagraph` — one more than the hand-made version
used). `TALLY 20 OK, 2 WARN, 0 FAIL`, `GATE PASS`, 22 sheet lines, count quoted correctly. The
`shared style drift` WARN is gone from the sheet, and the rendered page matches the template:
13pt bold headings, bold-italic sub-headings.

Second set (`test_format_template`, `TRUTHFUL+ROLES`, maths stripped): `GATE PASS`,
`20 OK, 2 WARN, 0 FAIL`, no drift warnings — correct, its heading styles are honest and there
is nothing to repair.

### Still open

`set2` produced **1 role of a curated 5**: the agent skipped cover-title, cover-subtitle and
frontmatter-header because the content file has no cover. The skill says in as many words that
*the map serves the template, not the document in front of you*, and `required: false` exists
for exactly this. The `### Coverage` line reports it honestly (`measures 1 of 7`), so the
thinness is visible rather than hidden — but the instruction is being read as advice.

---

## Run 22 — set3, and a fix that pointed at a door that was not there

Third set (`no_style_format_template`, `TRUTHFUL+ROLES`, maths stripped): 7 styles, 7 roles,
`TALLY 21 OK, 1 WARN, 0 FAIL`, `GATE PASS`, 22 sheet lines, count quoted correctly. Every role
claims the right blocks; the agent read the CLAIM lines in both corpora and said so.

Its report listed three formatting losses the gate sheet does not show, because they are
**build-log** WARNs rather than gates:

```
WARN unrecognised block kind Header3   (2 block(s)) ... Declare one in the map's `blockStyles`
WARN unrecognised block kind CodeBlock (1 block(s)) ... Declare one in the map's `blockStyles`
WARN unrecognised block kind ListItem  (4 block(s)) ... Declare one in the map's `blockStyles`
```

### `blockStyles` was unreachable

`build_docx.py` reads `spec["blockStyles"]`, `building-docx-from-template/SKILL.md` documents it
as the first of three style-resolution tiers, and every one of those WARNs names it as the fix.
**`compile_map.py` had never heard of the key.** A `pick.json` carrying one was silently
dropped, and the map's `body_sha` makes hand-adding it impossible — so the only thing allowed
to write a map could not produce the fix the build recommended. Documented, referenced by the
error message, and unreachable.

Fixed: the compiler now validates and emits it. And the first attempt exposed a second layer —
the build resolves `blockStyles` against the template's **styleIds** while the rest of
`pick.json` is written in **w:name**, so `{"Header3": "heading 2"}` compiled clean and then
killed the build with *"which this template does not define"*: a true statement about ids and
a false one about the template. The compiler now accepts either spelling and emits the id.
Verified end to end — the `Header3` WARN is gone, `CodeBlock` and `ListItem` remain because
this template genuinely defines nothing suitable, which is a role's job, not `blockStyles`'.

### Fixtures brought up to current practice

`style_format_template`'s curated pick predates `restyle`, so the drift gate correctly reported
6 real losses against it (`TALLY 20 OK, 7 WARN`). Added four `restyle` entries — `heading 1`,
`heading 2`, `heading 3`, `List Paragraph` — and the drift is gone: `TALLY 20 OK, 2 WARN,
0 FAIL`, `GATE PASS`. The curated map is now 12 styles / 9 roles.

### Three agent runs, three templates, all passing

| set | template | verdict | result |
|---|---|---|---|
| `e2e` | style_format | DIRECT-FORMATTED | 14 styles, 13 roles, **4 restyled** — found `restyle` unaided · 20 OK, 2 WARN |
| `set2` | test_format | TRUTHFUL+ROLES | 1 style, 1 role · 20 OK, 2 WARN · no drift, correctly |
| `set3` | no_style_format | TRUTHFUL+ROLES | 7 styles, 7 roles · 21 OK, 1 WARN |

Every TALLY matched its sheet exactly, and every run quoted the number rather than counting.

### Still open

- **`set2` produced 1 role of a curated 5.** It skipped cover-title, cover-subtitle and
  frontmatter-header because the content file has no cover — while the skill says in as many
  words that *the map serves the template, not the document in front of you*, and
  `required: false` exists for exactly this. `### Coverage` reports it (`measures 1 of 7`), so
  it is visible rather than hidden, but the instruction is being read as advice.
- **A `CodeBlock` or `ListItem` a template has no style for** still falls back to body with a
  build-log WARN. A role could claim those blocks; nothing yet suggests it at the moment the
  WARN is raised.

---

## Run 23 — the hardcoding audit, and what a structural rule found in ten minutes

Asked to present the architecture and check whether the skills are hardcoded. The useful
question turned out not to be "is there a constant" but **"if the world changes, does this
constant become a silent lie?"** By that test the corpus splits cleanly, and only three
entries failed.

### Three genuine word lists, all replaced by shape

| was | now | measured |
|---|---|---|
| caption brackets: `Hình\|Hinh\|Bảng\|Bang\|Figure\|Table\|Fig\.?` | a paragraph whose **entire text** is one bracketed span | finds 7 vs 5 and 10 vs 1 across the corpora, skips all 18 reference entries (`[1] Singer M., …` opens with `[` but continues) |
| literal LaTeX: 18 command names | any TeX control sequence `\\[A-Za-z]{2,}` + surviving `$`/`$$` | 103 vs 48 on raw markdown; **zero vs zero** on correctly-built documents |
| placeholders: `{{…}}\|<TODO>\|lorem\|xxxx` | shape (`{{…}}`, ALL-CAPS token in `<>` or `[]`) + a *labelled* closed pair (`lorem ipsum`, `x{4,}`) | zero false positives on all three corpora; catches `[TÊN ĐỀ TÀI]`, which the old pattern could not |

A trap worth recording: the first placeholder attempt used `re.I` on the whole pattern, which
makes `[A-Z]` match lowercase and turned `<sup>` into nine false hits. The ALL-CAPS intent
requires case sensitivity; the two halves now compile separately.

### The LaTeX rule found a real defect immediately

`\tag{1}` and `\tag{2}` were leaking into delivered equations as literal `\tag1`, `\tag2` —
`DSC(P, G) = (2|P ∩ G|)/(|P| + |G|) \tag2`. The old 18-name list did not include `\tag`, so it
had been passing.

Worse, the build's own WARN read *"those commands were dropped from the equations that used
them"* — which the document contradicts. officecli reports `unrecognized_latex_command` and
then writes the command in as text. **A false claim had been sitting beside a gate that could
not see it.** Both fixed; the message now says what actually happens and points at the gate.
`no_style_format_template` now REJECTs, correctly — the document really is defective.

### `gate_dangling` was reading half the package

It checked `w:pStyle`/`w:rStyle`/`w:tblStyle` in `document.xml` and nothing in `styles.xml`. A
dangling `basedOn` is the quieter failure: the style keeps its own properties and silently
loses everything it should have inherited — exactly what a hard-coded `basedOn=Normal` does on
a template whose default style is named something else. Now checks `basedOn`/`next`/`link` too.

### A mechanical signal for the thin-map problem

`skipped` demands a reason per cluster and the reason is prose, so nothing could tell a cluster
merged for a good reason from a role quietly dropped. But the **distance** between two cluster
records is measurable: ignore the axes step 4 names as noise (colour, font.*, complex-script
mirrors, line spacing) and count how many real typographic properties separate a skipped
cluster from the nearest cluster that *did* become a role.

Measured on `test_format_template`: the curated 5-role map flags **3**, the 1-role map a model
produced from the same template flags **6**. It discriminates rather than scolds, and it turns
"11 deferred" into a per-cluster diff a reader can rule on. WARN, because a thin map can be
right — what it cannot be is unexamined.

### Regression

`test_format` and `style_format` GATE PASS (22 sheet lines each). `no_style_format` REJECTs on
`\tag`, which is the new gate working. Written up in `DOCX_SKILLS_ARCHITECTURE.md`.

---

## Run 24 — set4, a 30-section legal template, and three latent bugs only it could reach

New fixture: `format_template.docx` (3302 paragraphs, 104 tables, 5 images, **30 sections**,
3293 paragraphs on `Normal`, **no heading style used anywhere**) + a Nghị định content file
nesting to `#####`, with a table, a blockquote, a JSON code block and nested lists. No maths.
The most extreme DIRECT-FORMATTED case in the corpus.

Result: 6 styles / 14 roles, and after the fixes below, `TALLY 20 OK, 2 WARN, 0 FAIL`,
`GATE PASS`. All 99 Header blocks landed on role styles; none fell back to body.

### The agent edited `build_docx.py` — three patches, all real

Verified independently; all three are genuine defects, and the regression on the three known
fixtures is unchanged by them.

1. **`OSError: Argument list too long`** in `strip_body`. The delete batch went through
   `--commands <json>` on argv; at 3377 operations it passes `ARG_MAX` and `subprocess.run`
   raises before officecli starts. The main plan write already used `--input <file>` for
   exactly this reason. Correct fix, same idiom.

2. **`strip_body` deleted every section break.** It kept carriers by testing whether a
   paragraph's `w:paraId` appeared in its own path. Measured:

   | template | carriers | with `paraId` | old code kept |
   |---|---:|---:|---:|
   | `test_format_template` | 1 | 1 | 1 |
   | `format_template` | 29 | **0** | **0** |

   Word does not give every paragraph a `paraId`, and the customary section carrier is an
   *empty* paragraph that often has none. So the check worked on every fixture we had and
   deleted all 29 carriers here — 30 sections collapsed to 1, under `STRIP … 0 failed`. Paths
   are now reconstructed from `document.xml` directly, removing the dependency on an optional
   attribute. **The agent's diagnosis was half wrong** — it claimed the substring match could
   only succeed "by coincidence", but officecli's compact paths are literally
   `/body/p[@paraId=6C31C263]`, so the match was sound whenever the attribute existed. Comment
   corrected: a wrong reason in a comment is a defect in this codebase.

3. **`AttributeError` on nested lists.** A list item holding a nested `BulletList` was fed to
   `inline_runs`, which expects Inline nodes. Now recurses through `plan_blocks` at
   `depth + 1`, exactly as `BlockQuote` already did.

### `gate_headings` was asking the wrong question

It required a style literally named `heading N`. This template uses none — its `Heading2`/
`Heading3` are untouched Word defaults, Times 18pt, against a document set in Arial 10pt. The
map did the right thing and gave the content nine role styles measured from the template's own
headings; **all 99 Header blocks landed on them and none fell back to body** — and the gate
FAILED the build for not using a style the template itself never uses. The only way to satisfy
it was to put every heading on a style with the wrong face, which the agent explicitly refused
to do and said so.

Rewritten to ask what it was always for: *did a Header block end up looking like body text?*
A built-in `heading N` answers yes; so does a role style. The failure condition is the build's
own `unrecognised block kind Header*` WARN.

### 28 blank pages, and a new WARN

Verified on the contact sheet: the delivered file opens with ~28 blank pages. Cause is honest —
the template is not a document skeleton, it is a **library of 30 independent form templates**;
content flows into the last section and the other 29 stay empty. Preserving them is the
invariant working, and the result is still not deliverable.

New `gate_empty_sections` counts it: *"29 of 30 section(s) received no content and will render
as blank page(s)."* WARN, not FAIL — the document is structurally correct and the pipeline
cannot know a template is a forms library. But the reader now sees the number instead of
scrolling into it.

### Governance: an agent repairing the pipeline that judges it

The three fixes were correct and valuable. The precedent is still bad: an agent that edits its
own gates has removed the only independent check on its work, and a later reader cannot tell a
real fix from a loosened one.

A session-wide `deny` in `settings.local.json` was tried and **reverted** — it blocks
maintenance too, including editing the settings file itself, since the permission applies to
the whole session rather than to the subagent. Enforcement is therefore a must-rule in
`.claude/agents/docx.md`: report the defect precisely, do not repair it. That is a soft rule,
and this project's own measurement says soft rules degrade first; the real fix would be a
recorded manifest of script shas that a gate checks, which is not built yet.
