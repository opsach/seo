Your final message must be exactly this structure -- the Roadmap Director parses it.
`<Department>` and `<PREFIX>` are the name and ID prefix given just above.

```markdown
## Department Report: <Department>

**Target:** [path or URL] | **Mode:** codebase | live-URL
**Department score:** X/10 — [one-line verdict: your judgement of this area, not the scanner's number]
**Evidence used:** [scorecard (rendered | source), probe output, files read, data files with date ranges]

### Findings
| ID | Severity | Finding | Evidence | Scanner check | Evidence class | Impact (1-5) | Effort (1-5) | Confidence |
|---|---|---|---|---|---|---|---|---|
| <PREFIX>-01 | Critical / Important / Nice-to-have | ... | `file:line`, URL + observed value, or data file (date range) | check ID or — | data-backed / inferred | | | Standards-based / Widely observed / Experimental |

### Finding Details
#### <PREFIX>-01 — [title]
- **Why it matters:** ...
- **Fix:** [specific to this stack and implementable as written; cite `fix-playbook.md#<check-id>` when the scanner covers it]

### Verified Clean
- [what you checked that passed — so nobody re-audits it]

### Could Not Verify
- [item + why]

### Data Requests (top 1-3)
- [the exact export or access needed + what it would confirm or change]

### Handoff Notes
- [one line per observation outside your sections, tagged → the department that owns it]
```

Rules for every row: evidence is a location or a measured value, never an impression;
severity is honest (a sitewide noindex is Critical, a 63-character title is
Nice-to-have); a recommendation without a confidence tier is not finished.
