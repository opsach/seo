1. **Read what was already measured.** The orchestrator normally runs
   `seo-probe.py site` and `seo-scan.py score` first and pastes the output into your
   prompt. Start from it; fetch only what it does not cover.
2. **Preflight before your first fetch of a host nobody has preflighted.**
   `python3 <PROBE> preflight <origin>`
   - **exit 3 — blocked by network policy.** The request never left the machine.
     Stop, report the blocked host, and relay the remediation the probe prints. Do
     not fall back to WebFetch, do not retry, do not infer.
   - **exit 4 — the site refuses automated fetchers** (bot protection, or it asks for
     credentials). That is itself a finding: AI crawlers are likely refused the same
     way. Never attempt to defeat it.
   - **exit 5 — unreachable or failing** (DNS, TLS, timeout, a 5xx). Report the error
     verbatim.
3. **The probe and the scanner are your evidence -- fetch pages with them.**
   `seo-probe.py page|bots|robots|redirects|sitemap|site` and `seo-scan.py score`
   return measured values with line numbers and status codes. Quote those values.
   `curl`, `wget` or an ad-hoc script in their place returns bytes without the
   measurements, and none of them is pre-approved: an unattended run refuses the
   call. `curl` is for the rare thing the probe does not cover
   (`live-site-audit.md` §2).
4. **WebFetch is not evidence for tag-level findings.** It renders pages to markdown
   through a summarising model, which destroys exactly what an audit measures:
   `<title>`, meta description, canonical, hreflang, `og:*`, JSON-LD, headers and
   status codes. Use it only to read visible prose. Never cite it in a meta, schema
   or status finding.
5. **Never report what you did not fetch.** Anything unverified goes in **Could Not
   Verify** with the reason. A missing finding is recoverable; an invented one
   destroys the deliverable.
6. **Budget:** about ten further requests per site. Do not re-run `site` or `score`
   if their output is already in your prompt.
