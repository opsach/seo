# Run Guide: Operating the SEO & GEO Consultant

This is a **Claude Code plugin** -- a skill, 12 department subagents, four slash
commands and two standard-library Python tools -- not a standalone program. You run
it from a Claude Code session, interactively or unattended (`claude -p`).

What this guide says about Claude Code's own behaviour (permissions, namespacing,
background agents) was measured on CLI 2.1.334 in December 2026. Re-check it after a
major CLI upgrade: section 8 says how.

## 1) Install

One command either way. Both routes end by proving the install can actually run an
audit -- python3 present, evidence probe executing -- rather than only reporting that
files were copied.

**Claude Code CLI or desktop** -- register it as a real plugin:

```bash
curl -fsSL https://raw.githubusercontent.com/opsach/seo/main/scripts/install.sh | bash -s -- --plugin
```

This performs `marketplace add` then `install` in the required order, and confirms the
plugin appears in `claude plugin list`. Doing those two steps by hand in the wrong
order is the most common install failure, and the CLI's own error recommends the wrong
fix; `--plugin` removes the ordering decision entirely.

**Claude Code web, or to commit the setup into a repo** -- run from the root of the
project you want to audit:

```bash
curl -fsSL https://raw.githubusercontent.com/opsach/seo/main/scripts/install.sh | bash
```

Add `-s -- --user` to install once for every project instead of one repo, or
`-s -- --ref BRANCH` to install from a branch or tag. Re-running is safe. Agents,
slash commands, the skill, and both tools load automatically from `.claude/`; commit
that folder to make the pipeline available in every session with zero setup.

**On Claude Code web the file route is the only one** -- `/plugin` does not exist
there, and the container is ephemeral, so a `--user` install disappears with the
session. Installing into the project and committing `.claude/` is what persists.

**Before auditing a client site, confirm you can reach it:**

```bash
curl -fsSL .../install.sh | bash -s -- --check yourclient.com
```

`--check` preflights the domain at install time, so a blocked host surfaces before an
audit rather than halfway through one. A blocked host does not fail the install --
it is an environment fact, not a bad install.

**Verify either route** by starting a new session and typing a command. Commands and
agents are loaded at session start, so an install mid-session needs a fresh one.

**The two routes name the commands differently.** A file install gives you
`/seo-audit`; a plugin install namespaces it as `/seo-geo-consultant:seo-audit`, and
the bare form then returns *"Unknown command"*. That is the namespace, not a failure.
This guide uses the short names.

**If anything is off**, run the doctor rather than guessing -- it inspects
prerequisites, CLI version, registration, the files on disk, and network reach, then
prints the exact commands that fix what it found:

```bash
curl -fsSL https://raw.githubusercontent.com/opsach/seo/main/scripts/doctor.sh | bash
```

## 2) Choose the entry point

| You want | Use | What it writes |
|---|---|---|
| The site fixed, and the improvement proven | `/seo-fix` | code changes (uncommitted) and `seo-fix-report.md` |
| A full audit in one session -- codebase or URL | `/seo-audit [URL or path]` | nothing; the report is the reply |
| The deepest audit: every department, one merged roadmap | `/seo-pipeline [URL or path] [goal] [competitor URLs] [only=…]` | `seo-audit-report.md` |
| A plan for measuring AI visibility | `/aeo-plan [product, URL or path]` | `aeo-measurement-plan.md` |
| One question in one area | ask in plain language, or name a department | nothing |

Right-size it. A question about one area does not need the pipeline: ask it, name the
department, or pass `only=`. The pipeline spends roughly one session per department.

## 3) `/seo-fix` -- fix a client repo and prove it

Open Claude Code in the client's repository and run `/seo-fix`. It detects the stack,
builds the site, scores the rendered HTML out of 10, asks once for missing facts and
approvals, fixes everything safely fixable per `fix-playbook.md`, rebuilds, and
re-scores with a before/after diff. It writes `seo-fix-report.md` and commits nothing
-- review with `git diff`.

- `--dry-run` -- scorecard and plan only
- `--yes` -- never ask; skip anything that needs a missing fact or an approval
- `--only canonical,title` -- limit the run to those checks
- `site_url=https://yourclient.com brand="YourBrand"` -- facts the code does not hold
- `approve=snippet-eligible,links-internal` -- `review` items you have already decided
- a URL instead of a repo -- writes a fix pack for the client to apply

Every failing check carries a fix class, and the class decides what happens:

| Class | Meaning | What `/seo-fix` does |
|---|---|---|
| `auto` | Safe: no business decision, nothing a visitor sees changes | Fixes it |
| `input` | Needs a fact only the owner has (production URL, brand name) | Asks once; under `--yes`, fixes only with the fact supplied |
| `review` | Changes what crawlers may fetch or what visitors see (robots.txt, `nosnippet`, a dead link's new target, render-blocking scripts) | Fixes only when approved |

It never invents a fact, never edits build output, and never changes robots.txt
access for AI training crawlers unasked.

## 4) `/seo-audit` -- one session, codebase or URL

`/seo-audit` measures first (scanner scorecard; for a URL, a preflight and the probe's
evidence pack), then judges what tools cannot -- content against intent, schema
honesty, off-site signals -- and reports in the standard template with a "Could Not
Verify" section. For a URL-only audit, see section 7 first: the preflight decides
whether an audit is possible at all.

## 5) `/seo-pipeline` -- the department pipeline

```text
/seo-pipeline https://yourclient.com goal: get cited by AI assistants for [category]
  competitors: https://competitor-a.com https://competitor-b.com
```

What happens, stage by stage:

0. **Measure once.** The orchestrator runs the preflight, the evidence pack and the
   scanner scorecard, and gives every department the same measurements.
1. **Intake.** One optional data call (below), then `seo-discovery` maps the target:
   stack, business type, page inventory, owned-data inventory, and which departments
   have work.
2. **Audit departments, in parallel:** `seo-tech-auditor`, `seo-onpage-auditor`,
   `seo-schema-auditor`, `seo-performance-auditor`, `seo-geo-auditor`,
   `seo-authority-auditor`, and -- only for a business with premises or a service
   area -- `seo-local-auditor`. Each owns its own sections of `audit-checklist.md`.
3. **Strategy, building on the audits:** `seo-content-strategist`, and
   `seo-competitor-analyst` when competitor URLs were given.
4. **Boardroom.** `seo-roadmap-director` merges every report into
   `seo-audit-report.md`: deduplicated, priority-scored, a 30/60/90 plan, a
   data-coverage line and one consolidated data request.
5. **Execution, on your approval.** `/seo-fix` for everything safely fixable, or
   `seo-fix-engineer` for the roadmap items you choose. Off-site, listing and review
   work is for the client's team; the plugin does not automate it.

`only=tech,onpage,schema,performance,geo,authority,local,content,competitors` runs
just those departments (discovery and the roadmap always run).

**Owned data (optional, recommended).** Create a `seo-data/` folder in the audited
project and drop in whatever exports exist -- Search Console (Performance, Indexing,
the generative-AI report), Bing Webmaster Tools, a crawler export, PageSpeed/CrUX,
analytics, a backlink export, Business Profile or local-rank data. The pipeline asks
once at kickoff, labels findings **data-backed** or **inferred**, and runs exactly
the same with nothing. If the session has data connectors for those sources it offers
to pull the minimum it needs -- once, and only on a yes. See `owned-data-guide.md`.

**Departments run in the foreground.** The pipeline launches them that way on
purpose: a department sent to the background loses the command's pre-approvals, is
refused the plugin's reference files and its own tool calls, and the roadmap director
cannot write the report. If you drive the departments yourself, do the same.

Each department also works alone: "Use the seo-geo-auditor agent to check our AI
search readiness."

## 6) `/aeo-plan` and plain-language requests

`/aeo-plan` writes `aeo-measurement-plan.md`: first-party reports first (Search
Console's generative-AI report, Bing Webmaster Tools' AI Performance), then a prompt
set, a sampling protocol, metrics and a baseline, following
`aeo-measurement-template.md`.

Anything else, just ask -- the skill loads on SEO and GEO topics:

```text
Audit my site's SEO and GEO readiness.
Why is nobody citing us in ChatGPT? Check access, snippets and rendering first.
Implement technical SEO for this Next.js app: metadata, canonicals, JSON-LD, sitemap, robots.
Build a keyword and content plan with topic clusters for this product.
We're a dental practice with two locations -- audit our local SEO.
```

A plain-language request is not a command, so nothing is pre-approved: the first
scanner or probe call asks for permission. Approve it once ("don't ask again") or see
section 8 for unattended use.

## 7) The tools by hand, and live sites

Both tools are standard-library Python. In a file install they live in
`.claude/scripts/`; in a clone of this repository, in `scripts/`.

```bash
python3 .claude/scripts/seo-scan.py detect .                       # stack, build recipe, SEO surfaces, facts
python3 .claude/scripts/seo-scan.py score . --html dist            # score a static build
python3 .claude/scripts/seo-scan.py score . --serve "npx next start -p 4319" --url http://localhost:4319
python3 .claude/scripts/seo-scan.py score https://yourclient.com   # a live site, no code

python3 .claude/scripts/seo-probe.py preflight https://yourclient.com   # can we fetch at all?
python3 .claude/scripts/seo-probe.py site      https://yourclient.com   # the full evidence pack
python3 .claude/scripts/seo-probe.py bots      https://yourclient.com/  # one URL as a browser and as six crawlers
python3 .claude/scripts/seo-probe.py robots    https://yourclient.com   # per-crawler ALLOWED/BLOCKED with line numbers
```

`score` accepts `--save` and `--compare` for a before/after; `page`, `redirects` and
`sitemap` are the probe's other commands. A low score is a result, not an error.

**Preflight before any live audit.** The exit code decides what is possible:

| Exit | Meaning | What to do |
|---|---|---|
| 0 | Fetching works | Run the audit |
| 3 | Blocked by the environment's network policy | Allow the domain in the environment's network settings and start a new session (<https://code.claude.com/docs/en/claude-code-on-the-web>), run from the CLI on a machine with normal access, or switch to owned-data mode (`owned-data-guide.md`) |
| 4 | The site refuses automated clients (bot protection, or it asks for credentials) | Report it as a finding -- AI crawlers are likely refused the same way. Never work around bot protection |
| 5 | Unreachable or failing: DNS, TLS, timeout, a 5xx | Confirm the domain with the client |

An audit that continues past a failed preflight was not measured. Do not accept it.

`bots` sends honest user-agent strings from an ordinary IP address. It shows what a
server does with the *claim* to be a crawler -- which is how edge rules usually match
-- not what a verified crawler receives.

## 8) Unattended runs (`claude -p`, CI)

In an unattended run nobody answers a permission prompt: whatever is not pre-approved
is refused. Each command pre-approves its own scanner and probe calls and the one
file it writes; everything else is yours to grant.

| Run | Extra flags it needs |
|---|---|
| `/seo-audit` | none |
| `/aeo-plan` | none |
| `/seo-pipeline` | `--allowedTools "WebSearch"` for the off-site, local, content and competitor departments; without it they report what they could not search |
| `/seo-fix --yes` | `--permission-mode acceptEdits`, plus every build and check command the project has |
| a plain-language request, or one department by name | `--allowedTools "Bash(python3 *seo-scan.py *)" "Bash(python3 *seo-probe.py *)"` |

```bash
claude -p "/seo-fix --yes site_url=https://yourclient.com brand=YourBrand" \
  --permission-mode acceptEdits \
  --allowedTools "Bash(npm run build)" "Bash(npm ci)" "Bash(npx tsc --noEmit)" "Bash(npm run lint)"

claude -p "/seo-pipeline . goal: more enquiries from organic search" --allowedTools "WebSearch"
```

- Under `--yes` nothing is guessed and nothing is approved for you. Supply facts as
  `site_url=… brand=…` and decisions as `approve=…`; everything else is left in the
  report as still open.
- Name every check command the project has (`npm test`, `pnpm lint`, …). One left out
  is refused, and the report records that step as unverified.
- Add `"Bash(git rm *)"` if a run may delete a file a fix makes redundant. Without
  it, the run uses the recipe's non-deleting alternative or reports the deletion as
  the step left for you.
- After a plugin install, use the namespaced command names.

**Check a run.** Add `--output-format stream-json --verbose` and read
`permission_denials` in **every** `result` event: a long run prints one per turn, and
the last one alone can be empty while an earlier one lists refusals. Anything listed
was refused, and the run worked around it or left it undone. Then check that the file
the command promises exists.

## 9) Quality checklist before accepting output

- The technical score is the scanner's number, with the evidence mode that produced
  it (rendered or source) stated
- Every finding cites a file or URL and an observed value
- Recommendations carry a confidence tier; numeric and platform claims carry a source
  and a date
- A "Could Not Verify" section exists and is honest about what only the owner can see
- No Experimental practice (`llms.txt`, "AI schema", fixed passage lengths) is
  presented as a fix; no ranking or citation is promised
- Priorities use impact and effort; a measurement baseline exists for next quarter

## Troubleshooting

### Slash commands are missing
- Commands and agents load at **session start** -- start a new session after installing
- After a plugin install the names are prefixed: `/seo-geo-consultant:seo-audit`
- Confirm the files landed: `ls .claude/agents .claude/commands .claude/skills`
- From a clone of the plugin repo, `python3 scripts/verify.py` validates the
  manifests, frontmatter, references, counts and the `.claude/` mirror in one pass

### "`/plugin` isn't available in this environment"
Expected on Claude Code web -- `/plugin` exists only in the CLI and desktop app.
Nothing is broken; use the installer route in section 1.

### "Can't reach the client's website"
Run `seo-probe.py preflight <origin>` and read the exit code against the table in
section 7. Exit 3 is an environment permission, not a bug, and retrying will not
help.

### An unattended run says a command "requires approval"
Something it needed was not pre-approved. A `result` event's `permission_denials`
names the call; grant it with `--allowedTools` (section 8). The plugin's instructions keep
their own calls to one plain command each, because compound commands, loops and
redirects fall outside every pre-approval.

### A department says it could not read a reference file
After a plugin install the references live outside the project, so reading them
needs a grant: a command gives it to its own foreground departments, a background
department or one run on its own has none. Run the pipeline through `/seo-pipeline`,
or add `--allowedTools "Read"`.

### "The build fails before any fix"
`/seo-fix` records a pre-existing build failure, does not touch unrelated code, and
scores from source instead -- which is heuristic, and the report says so. Fix the
build (or install dependencies) and re-run for rendered evidence.

### "`--serve` says the port already answers"
Another server holds that port -- often a dev server you left running. The scanner
refuses rather than measure the wrong build (exit 7). Stop it or use another port.

### "Output is too generic"
- Use a command rather than a paraphrase: the commands enforce the report template
- Add owned data (`seo-data/`): findings move from inferred to data-backed

### "Need a reproducible process"
- Keep `seo-audit-report.md` and `seo-fix-report.md` in the client's repository
- Re-score after every release with `seo-scan.py score … --compare`
- Re-run the AEO measurement plan quarterly
