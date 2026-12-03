# SEO & GEO Consultant Plugin for Claude Code

A Claude Code plugin that works like a senior SEO and GEO (Generative Engine
Optimization) consultancy: it **measures** a site, **fixes** what the code allows,
**proves** the result with a before/after score, and tells you honestly what is left
for people to do. It covers technical SEO, structured data, content, local SEO,
off-site authority and visibility in AI search (Google AI Overviews and AI Mode,
ChatGPT, Perplexity, Copilot, Claude).

## What It Does

- **One-command fixing with proof** -- `/seo-fix` scores the site out of 10 from its
  real rendered HTML, fixes everything safely fixable in the code, rebuilds, and
  re-scores to show the before/after.
- **Measured audits, not impressions** -- two stdlib-only tools fetch the actual
  bytes: status codes, head tags (and whether they are really in `<head>`), robots
  rules per crawler, what each crawler is served at the CDN, JSON-LD parse errors,
  hreflang reciprocity, broken links, soft 404s. Findings cite those values.
- **Technical SEO** -- crawl access, indexation, canonicals, redirects and host
  variants, sitemaps, hreflang, Core Web Vitals risk, server vs client rendering.
- **AI search (GEO/AEO)** -- AI crawler access at robots.txt *and* at the edge,
  permission to quote (`nosnippet`, `max-snippet`), quotable content, and measurement
  with the first-party AI reports before any prompt sampling.
- **Content, local and off-site** -- intent maps, topic clusters and briefs; business
  facts, listings and reviews for local businesses; links, brand mentions and entity
  consistency.
- **Multi-stack implementation** -- recipes built and measured on real projects:
  Next.js App Router, React SPAs (Vite/CRA) with prerendering, plus Astro, Nuxt,
  SvelteKit, Gatsby, Hugo, Jekyll, Eleventy, static HTML, WordPress, Shopify and site
  builders.
- **Multi-agent pipeline** -- 12 department subagents (intake, seven audit
  departments, content strategy, competitive intelligence, the roadmap, and
  implementation) that merge into one prioritized 30/60/90 plan.
- **Evidence discipline** -- every recommendation carries a confidence tier, every
  platform fact a source and date, and practices with no measured effect (`llms.txt`,
  "AI schema", fixed passage lengths) are reported as optional, never scored or sold.

## When It Triggers

The skill activates automatically when you mention:
- SEO, GEO, AEO, search visibility, rankings or organic traffic
- Meta tags, canonical URLs, hreflang, structured data, schema markup, JSON-LD
- Sitemaps, robots.txt, Open Graph, Core Web Vitals
- AI search: ChatGPT, Perplexity, AI Overviews, Copilot, "get cited by AI"
- Keyword research, content strategy, backlinks, Google Business Profile
- Building landing pages, marketing pages, or blog pages

## Quick start (Claude Code CLI)

Copy these three lines. Nothing else is required.

```bash
# 1. Install (terminal, not inside a Claude Code session)
curl -fsSL https://raw.githubusercontent.com/opsach/seo/main/scripts/install.sh | bash -s -- --plugin

# 2. Optional -- confirm you can actually reach the site you intend to audit.
#    On its own, --check only checks: it installs nothing and changes no directory.
curl -fsSL https://raw.githubusercontent.com/opsach/seo/main/scripts/install.sh | bash -s -- --check yourclient.com
```

Quit Claude Code and reopen it (components load at session start), then inside the
session:

```
/seo-geo-consultant:seo-audit https://yourclient.com     # audit a live site
/seo-geo-consultant:seo-fix                              # in the client's repo: fix + prove it
```

That installs for **your user account**, so it works in every project. Prefer the
short `/seo-audit` command instead? Use the file route below -- plugin commands are
namespaced, file-route commands are not.

Names this plugin uses, if you ever need them by hand: marketplace `opsach-seo`,
plugin `seo-geo-consultant`, repo `opsach/seo`.

---

## Install

**One command.** Pick the line matching where you run Claude Code. Both are safe to
re-run, and both finish by proving the install can actually run an audit -- not just
that files landed.

### Claude Code CLI or desktop -- register it as a plugin

```bash
curl -fsSL https://raw.githubusercontent.com/opsach/seo/main/scripts/install.sh | bash -s -- --plugin
```

This runs `marketplace add` and `install` for you **in the required order** (the
ordering trap below is the single most common install failure), confirms the plugin
appears in `claude plugin list`, then checks that `python3` and the evidence probe
really execute. Re-running it is a no-op on an already-installed plugin.

> **Plugin commands are namespaced.** After this route the commands are
> `/seo-geo-consultant:seo-fix`, `/seo-geo-consultant:seo-audit`,
> `/seo-geo-consultant:seo-pipeline`, and `/seo-geo-consultant:aeo-plan`. The bare `/seo-audit` returns *"Unknown command"* --
> that is the namespace, not a broken install. The file route below is the one that
> gives you the short names.

### Claude Code on the web, or to commit the setup into a repo

```bash
curl -fsSL https://raw.githubusercontent.com/opsach/seo/main/scripts/install.sh | bash
```

Run it from the root of the project you want to audit. It copies the skill, the 12
agents, the 4 slash commands, and the two stdlib-only tools (`seo-probe.py`,
`seo-scan.py`) into that project's `.claude/` directory. Claude Code auto-loads
`.claude/` -- no `/plugin` command, which the web does not have. Commands keep their
short names here: `/seo-fix`, `/seo-audit`, `/seo-pipeline`, `/aeo-plan`.
**Commit `.claude/`** and every future session on that repo -- CLI, desktop, or web --
gets the full pipeline with zero setup.

### Confirm a client site is reachable before you audit it

```bash
curl -fsSL .../install.sh | bash -s -- --check yourclient.com
```

`--check` preflights the domain and tells you, at install time, whether live audits
will work from this machine -- rather than letting you discover a blocked host halfway
through an audit. A blocked host is reported as an environment fact and does **not**
fail the install.

```bash
# other useful forms
curl -fsSL .../install.sh | bash -s -- --user           # every project, not just this one
curl -fsSL .../install.sh | bash -s -- --ref my-branch  # install from a branch or tag
./scripts/install.sh --target ../client-site            # from a clone, into another project
./scripts/install.sh --uninstall                        # clean removal
```

<details>
<summary>Doing the plugin install by hand instead</summary>

**Two commands, and the order matters.** Adding the marketplace first is not optional --
installing first fails with an error that sends you the wrong way (see the table below).
This is exactly what `--plugin` automates.

```
/plugin marketplace add opsach/seo
/plugin install seo-geo-consultant@opsach-seo
```

`/plugin` exists in the CLI and desktop app. It is **not** available in Claude Code on
the web.

> **Where you type it matters.** `/plugin ...` goes at the `>` prompt *inside* a running
> Claude Code session. `claude plugin ...` goes in your *terminal*, at the shell prompt.
> Never the `claude` prefix inside the session; never the leading slash outside it.
> Mixing the two is a common install failure, and it does not announce
> itself -- inside a session, a shell command is just read as a message.

The terminal equivalents:

```bash
claude plugin marketplace add opsach/seo
claude plugin install seo-geo-consultant@opsach-seo
claude plugin details seo-geo-consultant   # inventory + token cost
```

Note that the marketplace is named **`opsach-seo`**, not `seo` -- it does not match the
repo path you pass to `marketplace add`. `@opsach-seo` is the suffix `install` wants.

</details>

A correct install reports **Skills (5)** and **Agents (12)**. The four slash commands
are listed under Skills — `aeo-plan`, `seo-audit`, `seo-fix`, `seo-pipeline`, alongside
the `seo-geo-consultant` skill itself — because current Claude Code surfaces commands
and skills in one inventory. Always-on cost is roughly 2.6k tokens; the rest loads on
invoke.

Verified on Claude Code CLI 2.1.334 (December 2026) by installing from a local clone
of this repository as the marketplace; the GitHub-sourced route installs from `main`.

### Install troubleshooting

**If an install misbehaves, do not guess -- run the doctor:**

```bash
curl -fsSL https://raw.githubusercontent.com/opsach/seo/main/scripts/doctor.sh | bash
```

It checks prerequisites, the CLI version, the files actually on disk in all four
install locations, marketplace and plugin registration, and network reachability --
then prints a deduplicated, ordered list of the exact commands that repair whatever
it found. Exit 0 means the plugin is usable.

The two install routes are alternatives, so the doctor never asks you to run both.
After a file install it reports the unregistered marketplace as expected and
still exits 0; if it ever finds *both* a marketplace plugin and a file copy, it flags
the duplicate -- two copies of the skill, agents and commands load in every session --
and names the one command that removes the redundant one.

| Symptom | Cause | Fix |
|---|---|---|
| `Plugin "seo-geo-consultant" not found in marketplace "opsach-seo" ... try marketplace update` | You ran `install` before `marketplace add`. **The suggested `marketplace update` is wrong** -- there is nothing to update yet | `claude plugin marketplace add opsach/seo`, *then* install |
| `Plugin "seo-geo-consultant" not found in marketplace "seo"` | Used the repo name as the marketplace name | The marketplace is `opsach-seo`: `install seo-geo-consultant@opsach-seo` |
| Typing `claude plugin ...` does nothing / is answered as a chat message | Shell command typed at the in-session `>` prompt | Use `/plugin ...` inside a session, `claude plugin ...` in a terminal |
| `claude: command not found` after `npm install -g` | npm's global bin is not on `PATH` | Reopen the terminal; if it persists, use the file install -- it needs no CLI at all |
| `unknown command 'plugin'` | Claude Code 1.x -- the plugin system is 2.x | `npm install -g @anthropic-ai/claude-code@latest` |
| **"`/plugin` isn't available in this environment"** | Expected on Claude Code web — the command exists only in the CLI and desktop app | Use the file install. This is not a broken install |
| A web session "forgets" the plugin next time | Web containers are ephemeral; a `--user` install lives in `~/.claude` and does not survive | Install into the project and **commit `.claude/`** — that is what persists |
| A run stops at "Allow Bash: for d in …?" | Only a `--user` file install (or a relocated `CLAUDE_CONFIG_DIR`) needs this read-only path lookup; plugin and project installs resolve their toolkit with no shell command | Approve it once, or install via the plugin route or into the project |
| `/seo-audit` does not appear after installing | The session started before the files landed | Start a new session -- commands and agents are loaded at session start |
| `Unknown command: /seo-audit` after a **plugin** install | Plugin commands are namespaced; the short name belongs to the file route | Type `/seo-geo-consultant:seo-audit`, or install via the file route to get the short names |
| Agents report "plugin files not found" | Nothing installed in any of the searched locations | Re-run the installer; every agent resolves the reference and probe paths across plugin, project, and user installs |
| Live audit reports "blocked by network policy" | The sandbox's egress policy does not allow the client's domain -- not an install problem | See [Running against a client website](#running-against-a-client-website) |

Nothing above worked? **The file install cannot fail the way the plugin route can** -- it copies files
and verifies the result, with no marketplace, no registration, and no CLI involved.

Contributors can additionally check a clone with:

```bash
python3 scripts/verify.py        # manifests, frontmatter, references, counts, mirror, scanner tests
python3 scripts/test-scan.py     # the scanner's regression tests on their own
python3 scripts/sync-shared.py   # regenerate the shared blocks after editing scripts/shared/
```

## Fix a client site in one command

Open Claude Code in the client's repository and run:

```
/seo-fix                    # plugin install: /seo-geo-consultant:seo-fix
```

What happens:

1. **Detect** -- `seo-scan.py detect` identifies the stack (Next.js, Vite/CRA, Astro,
   Nuxt, SvelteKit, Gatsby, Remix, Docusaurus, Hugo, Jekyll, Eleventy, WordPress and
   Shopify themes, static HTML) and finds the facts already in the code: site URL,
   brand, language, logo, social profiles.
2. **Baseline** -- builds the site and scores the **real rendered HTML** out of 10
   across 39 deterministic checks (crawl & index, metadata, on-page structure,
   structured data, social sharing, AI search, performance hygiene). For
   server-rendered stacks the scanner starts the site's own server, crawls it, and
   stops it.
3. **One round of questions** -- only for facts it could not find (production URL,
   brand name) and approval for `review` items: anything that changes what crawlers
   may fetch or what visitors see (a `robots.txt` that blocks Google, a `nosnippet`
   directive, a dead link that needs a new target).
4. **Fix** -- every `auto` item without asking, following `fix-playbook.md` for the
   detected stack: titles and descriptions written from each page's own content,
   canonicals, head tags that reach `<head>`, real 404s, hreflang, Open Graph,
   JSON-LD, robots.txt, sitemap, alt text, image dimensions, heading structure. Never
   invented facts, never build output, never visual changes.
5. **Prove it** -- typecheck/lint/tests/build, then a re-score with `--compare`:
   every worked check must flip to pass, and regressions are flagged.
6. **Report** -- `seo-fix-report.md`: score before -> after, every change by file,
   verification results, and what still needs a fact, an approval, or content work.

Nothing is committed; review with `git diff`. `--dry-run` stops after the plan,
`--yes` never asks (for CI), `--only canonical,title` restricts the run. Given a URL
with no codebase, `/seo-fix` writes a **fix pack** (robots.txt, JSON-LD, proposed
titles and descriptions, platform steps) for the client to apply.

**Run it hands-off (headless or CI):**

```bash
claude -p "/seo-fix --yes" --permission-mode acceptEdits \
  --allowedTools "Bash(npm run build)" "Bash(npm ci)" "Bash(npx tsc --noEmit)" "Bash(npm run lint)"
```

Add `site_url=https://yourclient.com brand=YourBrand` to the prompt when the code does not
contain them, and `approve=next-image,…` for any `review` items you have already
decided -- under `--yes` nothing is ever guessed and nothing else is approved. Name every check command the
project has (`npm test`, `pnpm lint`, …) in `--allowedTools`; a command left out is
refused, and the report records it as unverified. Add `"Bash(git rm *)"` if an
unattended run may delete a file a fix makes redundant; without it the run uses the
recipe's non-deleting alternative or reports the deletion as the step left for you.

`--permission-mode acceptEdits` lets it edit files; `--allowedTools` names the build
commands your project needs. The scanner and probe are pre-approved by the command
itself.

The department pipeline runs unattended too. Separate the parts of the request so
none of them is mistaken for the target:

```bash
claude -p "/seo-pipeline . -- goal: more enquiries from organic search; competitors: https://competitor-a.com" \
  --allowedTools "WebSearch"
```

`WebSearch` is for the off-site, local, content and competitor departments; without
it they report what they could not search. `/seo-audit` and `/aeo-plan` need no extra
flags. A plain-language request (no slash command) has no pre-approvals of its own:
add `--allowedTools "Bash(python3 *seo-scan.py *)" "Bash(python3 *seo-probe.py *)"`.

### Verified end to end

Every command was run unattended with the flags above, and `permission_denials` was
read in **every** `result` event of the run (a long run prints several). Measured on
Claude Code CLI 2.1.334 with Sonnet 5.5 at medium effort, December 2026 -- one run
each, on small test projects:

| Run | Outcome | Time | Cost | Refused calls |
|---|---|---|---|---|
| `/seo-fix --dry-run`, default permissions | score and plan, no file touched | 16 s | $0.21 | 0 |
| `/seo-fix --yes` + facts + five approvals, static site | score 2.6 -> 9.5 | 63 s | $0.36 | 0 |
| `/seo-fix --yes` + facts + one approval, Next.js 16 app | score 5.1 -> 9.3, build passes, no regressions | 89 s | $0.47 | 0 |
| `/seo-fix <URL> --yes` (no code) | fix pack written, with the fetched evidence beside it | 46 s | $0.31 | 0 |
| `/seo-audit` | measured scorecard, every planted defect found | 83 s | $0.25 | 0 |
| `/aeo-plan` | `aeo-measurement-plan.md` | 61 s | $0.24 | 0 |
| `/seo-pipeline` with a goal and a competitor | 11 departments, one merged `seo-audit-report.md` | 9 min 25 s | $2.98 | 0 |
| `/seo-pipeline <URL> … only=tech,geo` | 4 departments, live-URL report | 4 min 35 s | $0.95 | 0 |
| a plain-language question | measured score and the three worst problems | 24 s | $0.15 | 0 |

What the table does not show: it is one run per row, not a benchmark, and cost grows
with the size of the site. The two `/seo-fix` runs stopped short of 10 on purpose --
what was left needed a file or a decision nobody had supplied (a missing image, a
favicon, an unapproved `review` item), and the report lists each one. The live runs
used a local test server, not a client's production site. Other models, Windows and
the data connectors were not part of these runs.


**What 10/10 means:** every applicable check passes on the rendered site. It is a
measure of technical SEO/GEO readiness, not a ranking prediction -- content quality,
authority and off-site presence are reported separately as work for humans. One
check (`llms-txt`) is advisory: it is reported and never scored, because the practice
has no measured effect.

## What's Included

### Skill: `seo-geo-consultant`

**10 workflow modes:**

1. **Fix Everything Fixable** -- the `/seo-fix` loop: score, fix, rebuild, re-score
2. **Full Audit (codebase)** -- scanner scorecard plus judgement of what tools cannot measure, in the standard report
3. **Live Site Audit** -- URL-only audits for prospects, clients and competitors when there is no code access
4. **Page Optimization** -- landing pages, articles and product pages for search and AI answers
5. **Technical Implementation** -- sitemaps, robots.txt, canonicals, hreflang, structured data, Core Web Vitals, with verified per-stack patterns
6. **AI Search (GEO/AEO)** -- access, permission to quote, rendering, quotable content, measurement
7. **Keyword & Content Strategy** -- intent-mapped targets, topic clusters, content briefs
8. **Local SEO** -- business facts, listings, location pages, reviews
9. **Authority & Off-Site** -- links, brand mentions, reviews, entity consistency
10. **Multi-Department Audit** -- the full pipeline below

### Slash Commands

- `/seo-fix [path or URL] [--dry-run] [--yes] [--only ids] [site_url=… brand=…] [approve=ids]` -- fix everything safely fixable, verify against the rendered site, report the score before and after
- `/seo-pipeline [URL or path] [goal] [competitor URLs] [only=tech,geo,…]` -- run the multi-agent department pipeline end to end; `only=` keeps a small question small
- `/seo-audit [URL or path]` -- a full single-session audit of the current project, or a URL-only live audit
- `/aeo-plan [product, URL or path]` -- a quarterly AI-visibility measurement plan: first-party reports, prompt set, sampling protocol, baseline

After a **plugin** install these are namespaced: `/seo-geo-consultant:seo-fix`, and
so on. A file install keeps the short names shown above.

### Agent Pipeline (12 department subagents)

`/seo-pipeline` runs specialist subagents like departments in a consultancy. The
orchestrator **measures once** (probe evidence pack + scanner scorecard) and hands the
same measurements to every department, so nobody re-fetches the site or contradicts a
colleague. Audits run in parallel, strategy builds on their findings, and one
boardroom merge deduplicates and priority-scores everything. Each audit department
owns specific sections of `audit-checklist.md` -- no section has two owners -- and
reports in one generated contract (ID, severity, evidence, scanner check, impact and
effort, confidence tier). Each agent also works standalone.

| Stage | Agent | Department |
|---|---|---|
| 1 | `seo-discovery` | Intake -- stack and business type, page inventory, SEO surfaces, owned-data inventory, which departments have work |
| 2 | `seo-tech-auditor` | Technical SEO -- crawl access, indexation, canonicals, redirects and hosts, soft 404s, broken links, sitemaps, hreflang, migrations |
| 2 | `seo-onpage-auditor` | On-Page -- titles, descriptions, headings, content against intent, images, internal linking, social cards |
| 2 | `seo-schema-auditor` | Structured Data -- JSON-LD coverage, validity, honesty, and which rich results still exist |
| 2 | `seo-performance-auditor` | Performance & Rendering -- is the content in the server's HTML; Core Web Vitals risk; scripts, images, fonts |
| 2 | `seo-geo-auditor` | AI Search (on-site) -- AI crawler access in robots.txt and at the CDN, snippet controls, quotable content, measurement readiness |
| 2 | `seo-authority-auditor` | Authority & Off-Site -- backlinks (from exports), brand mentions, reviews and directories, entity consistency, link-spam risk |
| 2 | `seo-local-auditor` | Local SEO -- business facts and their consistency, listings, location pages, reviews. Runs only for a business with premises or a service area |
| 3 | `seo-content-strategist` | Content Strategy -- intent map, topic clusters, consolidation, content briefs |
| 3 | `seo-competitor-analyst` | Competitive Intelligence -- the same scanner and probe pointed at competitors (optional) |
| 4 | `seo-roadmap-director` | Boardroom -- merges every report into `seo-audit-report.md` with a 30/60/90 plan |
| 5 | `seo-fix-engineer` | Implementation -- ships approved roadmap items (the only agent with edit rights) |

**Optional owned data:** drop Search Console (including the generative-AI report),
Bing Webmaster Tools, crawler, PageSpeed/CrUX, analytics, backlink or local-listing
exports into a `seo-data/` folder in the audited project and the departments use them
to verify findings at scale (labeled **data-backed** vs **inferred**). If the session
has data connectors for those sources, the pipeline offers to pull the minimum it
needs -- once, and only on your yes. No data? The pipeline runs exactly the same and
tells you which export would be most valuable next cycle. See `owned-data-guide.md`.

### Scanner and scorer: `scripts/seo-scan.py`

`seo-probe.py` measures what a live URL serves; `seo-scan.py` measures a **codebase,
its build output, or a live site** and turns the result into a fix plan. Standard
library only; it imports the probe's parsers so the two never disagree.

```bash
seo-scan.py detect  .                                   # stack, build recipe, SEO surfaces, facts
seo-scan.py score   . --html dist --save                # score a static build, keep a baseline
seo-scan.py score   . --serve "npx next start -p 4319" --url http://localhost:4319 --compare
seo-scan.py score   https://yourclient.com              # live site, no code
seo-scan.py imgsize public/hero.png                     # intrinsic size for width/height fixes
seo-scan.py len "Candidate title" "Candidate description"   # fits the 15-65 / 70-165 bands?
```

Each check reports pass/warn/fail with evidence and **the file to fix** -- rendered
pages are mapped back to their source route files for Next.js, Astro, SvelteKit, Nuxt
and Gatsby. Beyond the basics it catches the failures that are invisible in source:
head tags a framework streamed into `<body>` (re-fetched as Bingbot and four AI
crawlers, so the evidence names exactly which ones are still served them there), a
missing item that answers 200, a robots.txt group that silently drops the rules of
`*`, hreflang without return links, sitemap entries that redirect or are not
canonical, a page barred from snippets, and -- on a live origin -- http/https and
www/apex variants that do not converge and a CDN that refuses AI crawlers.

Every failure carries a fix class: `auto` (safe to fix), `input` (needs a business
fact such as the production URL), or `review` (changes behaviour or what visitors
see; needs approval). The scorecard also states the score reachable after the `auto`
+ `input` fixes, so the gap to 10/10 is explicit. Regression tests pin its verdicts
against fixture projects (`python3 scripts/test-scan.py`), including two correct
sites that must score exactly 10.0 -- one of them a real Next.js app.

### Evidence Toolkit: `scripts/seo-probe.py`

An SEO audit is a claim about specific bytes a server sent. `seo-probe.py` fetches
those bytes and reports measured values, so findings cite observations instead of
impressions. Python standard library only -- no pip install, no API keys.

```bash
seo-probe.py preflight https://yourclient.com     # can we fetch at all? if not, exactly why
seo-probe.py site      https://yourclient.com -n 5 # full evidence pack in about 25 requests
seo-probe.py page      https://yourclient.com/pricing [--json] [--ua googlebot]
seo-probe.py bots      https://yourclient.com/     # the same URL as a browser and as six crawlers
seo-probe.py robots    https://yourclient.com      # per-crawler ALLOWED/BLOCKED + line numbers
seo-probe.py redirects yourclient.com              # http/https x www/apex matrix + soft-404
seo-probe.py sitemap   https://yourclient.com      # URL count, lastmod honesty, stray hosts, path groups
```

Per page it measures status and redirect chain, TTFB, title and description lengths,
canonical, every robots signal (meta, bot-scoped meta and `X-Robots-Tag`, merged the
way engines merge them) and the resulting snippet eligibility, head tags that ended
up outside `<head>`, `html lang`, heading outline, body word count, JSON-LD `@type`s
**and parse errors with positions**, `og:`/`twitter:` coverage, hreflang, link and
image-alt gaps, render-blocking scripts, compression and cache headers -- plus a
**rendering verdict**: is the content in the server's HTML, or is the body an empty
SPA shell? That last line is usually the most valuable finding in a URL-only audit.

`robots` evaluates 20 crawler tokens under RFC 9309 -- search (Googlebot, Bingbot,
Applebot), AI search (OAI-SearchBot, Claude-SearchBot, PerplexityBot), AI user
fetchers (ChatGPT-User, Claude-User, Perplexity-User and others) and AI training
(GPTBot, ClaudeBot, Google-Extended, Applebot-Extended, CCBot and others) -- reports
the deciding rule's line number for each, and flags every rule a named group drops
by replacing `*`. `bots` fetches one URL as a browser, Googlebot, Bingbot, GPTBot,
OAI-SearchBot, ClaudeBot and PerplexityBot to expose edge refusals and
user-agent-dependent HTML. It sends honest user-agent strings from an ordinary IP: it
shows what a server does with the *claim*, not what a verified crawler receives.
`--out DIR` keeps the bytes a finding rests on -- a page's raw HTML, the live
`robots.txt`, the sitemap's URL list -- which is also how a URL-only fix pack gets its
`evidence/` folder.

Why this matters: `WebFetch` converts pages to markdown through a summarising model,
which discards titles, meta tags, canonicals, JSON-LD, and status codes -- everything
an SEO audit is about. The plugin's agents are instructed to treat it as prose-reading
only and never cite it as evidence for a tag-level finding.

### Reference Files

- `fix-playbook.md` -- Per-check, per-stack fix recipes for every `seo-scan.py` check: fix class, facts needed, order of operations, verification, and the URL-only fix pack
- `audit-checklist.md` -- The full audit scope (150+ items in 14 sections), which department owns each section, and which items the scanner measures
- `audit-report-template.md` -- The standard deliverable: measured technical score, severity and impact/effort matrix, findings by area, 30/60/90 roadmap, "Could Not Verify"
- `evidence-policy.md` -- Confidence tiers, source-and-date rules, and why Experimental practices are never scored
- `geo-optimization.md` -- AI search: how citation works, what Google says officially, crawler tokens, robots.txt and edge access, snippet and opt-out controls, the status of llms.txt, measurement, and a dated source table
- `aeo-measurement-template.md` -- Measuring AI visibility: first-party reports first, then a prompt set, sampling protocol, metrics and action mapping
- `nextjs-implementation.md` -- Next.js App Router patterns built and measured on Next.js 16: metadata, streaming metadata and `htmlLimitedBots`, real 404s, JSON-LD, sitemap, robots, OG images, Core Web Vitals, i18n
- `react-spa-implementation.md` -- Client-rendered React (Vite/CRA): head tags in React 19, a verified prerender step, hosting rules, SPA traps
- `cms-implementation.md` -- WordPress, Shopify and site builders: where each setting lives and the platform-specific traps
- `schema-templates.md` -- JSON-LD templates that parse, the rules for honest markup, and which types still earn a Google rich result
- `content-strategy.md` -- Search intent, keyword research from owned data outward, topic clusters, the content brief template, consolidation
- `authority-offsite.md` -- Links, brand mentions, reviews, listings and entity consistency: what is known, the audit procedure, and what never to recommend
- `local-seo.md` -- Businesses with premises or a service area: business facts, listings, location pages, reviews, tracking
- `live-site-audit.md` -- The URL-only audit procedure, tool discipline and limits
- `owned-data-guide.md` -- Client exports and data connectors: the `seo-data/` folder, file detection, per-department slices, data-backed vs inferred evidence, known breaks in the data
- `run-guide.md` -- Operator guide: install, the commands, headless use, troubleshooting


## How to Run This Tool

This project is a **Claude Code plugin/skill**, not a standalone CLI executable.

1. Install the plugin (see [Install](#install) above).
2. Open Claude Code in the website/app repo you want to improve -- or anywhere, if you're running a URL-only live site audit.
3. Use a slash command, or just ask:

```text
Audit my site's SEO and GEO readiness
```

```text
Why is nobody citing us in ChatGPT? Check access, snippets and rendering first
```

```text
Implement technical SEO for this Next.js app: metadata, canonicals, JSON-LD, sitemap, robots
```

See the full operational guide in `skills/seo-geo-consultant/references/run-guide.md`.

## Running against a client website

A URL-only audit needs one thing the plugin cannot provide for you: permission to
reach the client's domain from wherever Claude Code is running.

**Always preflight first.**

```bash
python3 .claude/scripts/seo-probe.py preflight https://yourclient.com
```

| Exit | Meaning | What to do |
|---|---|---|
| 0 | Fetching works | Run `/seo-audit https://yourclient.com`, `/seo-pipeline https://yourclient.com`, or `/seo-fix https://yourclient.com` for a fix pack |
| 3 | **Blocked by network policy** | The sandbox refused the connection before it left the machine -- see below |
| 4 | **The site refuses automated clients** | Bot protection, or it asks for credentials. Report it as a finding; AI crawlers are likely refused the same way. Never work around bot protection |
| 5 | Unreachable or failing | DNS, TLS, timeout or a 5xx -- confirm the domain with the client |

### Exit 3: the sandbox blocked it

Claude Code on the web runs in a sandbox whose **network policy** is chosen when the
environment is created. If that policy does not allow the client's domain, every
fetch is refused -- `curl`, `WebFetch`, and the probe alike. This is an environment
permission, not a bug, and retrying will not help. Three ways forward:

1. **Change the environment's network access** setting (or allowlist the client
   domain) and start a new session --
   see <https://code.claude.com/docs/en/claude-code-on-the-web>.
2. **Run from Claude Code CLI** on a machine with normal internet access.
3. **Switch to owned-data mode** -- ask the client for Search Console, crawler and
   PageSpeed exports, drop them in a `seo-data/` folder, and audit those. Often
   *better* evidence than fetching, because it covers the whole site rather than a
   sample. See `owned-data-guide.md`.

The agents enforce this: on exit 3 they stop and report the blocked host instead of
falling back to remembered facts about the brand. An audit that invents findings is
worth less than no audit.

## What the Plugin Teaches -- and What It Will Not Sell

Sources and dates for everything below are in `geo-optimization.md` (§14),
`schema-templates.md` (§1) and `authority-offsite.md`; platform facts are re-checked
when they are older than six months (`evidence-policy.md`).

- **GEO is SEO.** Google's AI features draw on the same index and ranking systems as
  Search, and Google says no special files, markup or content chunking are needed. A
  page that cannot be crawled, rendered and indexed is not available to be cited.
- **Access is decided twice.** robots.txt must not block the AI *search* crawlers and
  user fetchers, and the CDN must not refuse them at the edge. Blocking AI *training*
  crawlers is a separate licensing decision that the plugin never changes unasked.
- **A named robots.txt group replaces `*`.** Adding `User-agent: GPTBot` +
  `Allow: /` silently drops every `Disallow` the `*` group set for that crawler.
- **Permission to quote.** `nosnippet`, `max-snippet:0` and `noarchive` take a page
  out of snippets and AI answers even when it ranks.
- **Head tags must be in `<head>`.** Frameworks that stream metadata can deliver the
  title, canonical and robots tags inside `<body>` to crawlers that do not run
  JavaScript -- measured, with the fix, in `nextjs-implementation.md`.
- **Quotable beats formatted.** Say what the thing is and for whom, answer first, make
  sections stand alone, be specific, cite sources. A readability goal, not a word
  count.
- **Being described elsewhere matters.** Brand mentions on other sites track AI
  visibility more closely than links do (correlation studies, not guarantees).
- **Measure with first-party reports first** -- Search Console's generative-AI report
  and Bing Webmaster Tools' AI Performance -- then sample prompts with a protocol.
- **Retired is retired.** FAQ and HowTo rich results and the sitelinks search box are
  gone; markup still states facts, but nobody should be promised those features.
- **Not sold:** `llms.txt` as a visibility lever, "AI schema", fixed passage lengths,
  freshness cliffs, bought mentions. The scanner reports `llms.txt` as advisory and
  never scores it.

## Example Usage

```
> Audit my site's SEO and GEO readiness

> Add proper meta tags and structured data to my Next.js app

> How do I make my SaaS product show up in ChatGPT and Perplexity?

> Is Cloudflare blocking AI crawlers on my site?

> Run a live SEO/GEO audit of https://client-site.com -- I only have the URL, no code access

> Build a keyword and content plan with topic clusters for my product

> We're a dental practice with two locations -- audit our local SEO

> Why do competitors get cited instead of us?

> /seo-fix            (then review `git diff` and seo-fix-report.md)
```

## Credits

Originally based on [seo-geo-consultant by AndreasH96](https://github.com/AndreasH96/seo-geo-consultant) (MIT). This fork adds the AEO measurement framework, evidence/confidence policy, audit report template, run guide, live-site audit workflow, keyword/content strategy, React SPA and WordPress/Shopify implementation guides, local SEO and off-site authority references, the department pipeline, slash commands, plugin packaging, the `seo-probe.py` evidence collector, the
`seo-scan.py` scorer and `/seo-fix` loop with its fix playbook, and the
installer/verifier scripts.

## License

MIT -- see [LICENSE](LICENSE) (original copyright retained).
