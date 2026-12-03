#!/usr/bin/env python3
"""
test-scan.py -- regression tests for seo-scan.py against the fixtures in tests/fixtures.

Each fixture is a small project with known defects (or none). The scanner drives
/seo-fix, so a check that silently flips -- a false pass hides a real defect, a false
fail sends Claude to "fix" correct code -- is a product bug. These tests pin the
verdicts that matter, including the two Next.js behaviours verified against a real
build: a root-layout `canonical: '/'` is inherited by every page, `canonical: './'`
resolves per route.

Run from the repo root:  python3 scripts/test-scan.py      (exit 0 = all pass)
verify.py runs it too.
"""

from __future__ import annotations

import importlib.util
import json
import os
import socket
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCAN = os.path.join(ROOT, "scripts", "seo-scan.py")
PROBE = os.path.join(ROOT, "scripts", "seo-probe.py")
FIX = os.path.join(ROOT, "tests", "fixtures")

failures: list[str] = []
passed = 0


def ok(cond, label, detail=""):
    global passed
    if cond:
        passed += 1
        print(f"  ok    {label}")
    else:
        failures.append(label)
        print(f"  FAIL  {label}" + (f" -- {detail}" if detail else ""))


def score(*args):
    out = subprocess.run([sys.executable, SCAN, "score", *args, "--json"], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"seo-scan score {' '.join(args)} exited {out.returncode}: {out.stderr[-400:]}")
    return json.loads(out.stdout)


def expect(res, fixture, statuses):
    for cid, want in statuses.items():
        got = res["checks"][cid]["status"]
        ok(got == want, f"{fixture}: {cid} is {want}", f"got {got}: {res['checks'][cid]['evidence'][:2]}")


def load_scan():
    spec = importlib.util.spec_from_file_location("seo_scan", SCAN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    scan = load_scan()

    print("\nstatic-fixed -- a correct site must reach 10/10")
    res = score(os.path.join(FIX, "static-fixed"))
    ok(res["score"] == 10.0, "static-fixed scores 10.0", str(res["score"]))
    bad = {k: v["status"] for k, v in res["checks"].items() if v["status"] in ("fail", "warn")}
    ok(not bad, "static-fixed has no fail/warn", str(bad))

    print("\nstatic-broken")
    res = score(os.path.join(FIX, "static-broken"))
    expect(res, "static-broken", {
        "robots-search-open": "fail", "ai-crawlers": "fail", "robots-syntax": "warn",
        "schema-valid": "fail", "schema-org": "fail", "title": "fail", "title-unique": "fail",
        "h1": "fail", "img-alt": "fail", "html-lang": "fail", "viewport": "fail",
        "canonical": "fail", "font-display": "warn", "server-rendered": "pass",
        "links-internal": "fail", "snippet-eligible": "fail", "scripts-blocking": "warn",
        "img-dimensions": "fail",
        "robots-groups": "pass", "meta-in-head": "pass", "sitemap-urls": "na", "hreflang": "na",
        "host-canonical": "na",
    })
    ok(res["score"] <= 3.0, "static-broken scores <= 3", str(res["score"]))
    ok(res["checks"]["robots-search-open"]["class"] == "review",
       "blocking search engines is a review item, never an auto fix")
    ok(any("prices.html" in e for e in res["checks"]["links-internal"]["evidence"]),
       "the broken link is named with the page that carries it")
    ok(res["checks"]["links-internal"]["class"] == "review",
       "repairing links changes what visitors see: a review item, never an auto fix")
    ok(res["checks"]["llms-txt"]["status"] == "fail" and res["checks"]["llms-txt"]["weight"] == 0,
       "a missing llms.txt is reported but advisory (weight 0)")

    print("\nstatic-edge -- one defect per new check, in otherwise clean pages")
    res = score(os.path.join(FIX, "static-edge"))
    expect(res, "static-edge", {
        "robots-syntax": "pass",        # a Cloudflare Content-Signal line is not a syntax error
        "robots-groups": "fail",        # `User-agent: Googlebot / Allow: /` drops the * Disallow rules
        "meta-in-head": "warn",         # title/canonical delivered in <body> on one page
        "snippet-eligible": "warn",     # noarchive limits Copilot
        "sitemap-urls": "fail",         # a noindex page and a missing page are listed
        "links-internal": "warn",       # an orphan page
        "hreflang": "fail",             # invalid code + a version that does not link back
        "canonical": "fail",            # two conflicting canonicals on one page
        "title": "fail",                # two different <title> tags on one page
        "og-image": "fail",             # the tag is present, the image file is not
        "noindex-sitewide": "pass", "schema-article": "pass", "h1": "pass", "scripts-blocking": "pass",
    })
    ev = lambda cid: " ".join(res["checks"][cid]["evidence"])
    ok("Googlebot" in ev("robots-groups") and "/admin/" in ev("robots-groups") and "OAI-SearchBot" not in ev("robots-groups"),
       "robots-groups names the crawler that lost the rules, not the group that repeats them", ev("robots-groups"))
    ok("old/" in ev("sitemap-urls") and "gone/" in ev("sitemap-urls"), "sitemap-urls names both bad entries", ev("sitemap-urls"))
    ok("en_GB" in ev("hreflang") and "does not link back" in ev("hreflang"), "hreflang reports the code and the missing return link")
    ok("img/og.png is not in the build output" in ev("og-image"),
       "an og:image that points at a missing file fails, with the file named", ev("og-image"))
    ok(res["checks"]["robots-groups"]["class"] == "review" and res["checks"]["snippet-eligible"]["class"] == "review",
       "robots rules and snippet controls are review items")
    ok(not any(pg["ref"].startswith("old/") and not pg["noindex"] for pg in res["pages"]),
       '<meta name="robots" content="none"> is read as noindex')

    print("\nnext-app-broken -- source analysis")
    res = score(os.path.join(FIX, "next-app-broken"))
    expect(res, "next-app-broken", {
        "base-url": "fail", "canonical": "fail", "title": "fail", "title-unique": "fail",
        "description": "fail", "html-lang": "fail", "schema-escape": "fail", "schema-org": "warn",
        "sitemap-lastmod": "warn", "img-alt": "fail", "next-image": "warn", "og-tags": "fail",
        "server-rendered": "pass",
        "meta-in-head": "warn",   # generateMetadata on a dynamic route, no htmlLimitedBots
        "not-found": "warn",      # notFound() behind a loading.tsx answers HTTP 200
    })
    ok("loading.tsx" in " ".join(res["checks"]["not-found"]["evidence"]),
       "the streamed soft-404 names the loading file that causes it")
    ok("ROOT layout" in " ".join(res["checks"]["canonical"]["evidence"]),
       "root-layout canonical '/' is reported as inherited by every route")
    ok(any("app/about/page.tsx" in w for w in res["checks"]["title-unique"]["where"]),
       "title-unique points at the page file that lacks metadata")

    print("\nnext-app-fixed -- verified Next.js patterns must pass")
    res = score(os.path.join(FIX, "next-app-fixed"))
    expect(res, "next-app-fixed", {
        "base-url": "pass", "canonical": "pass", "title": "pass", "title-unique": "pass",
        "description": "pass", "description-unique": "pass", "html-lang": "pass", "og-tags": "pass",
        "og-image": "pass", "twitter-card": "pass", "favicon": "pass", "schema-org": "pass",
        "schema-escape": "pass", "robots-present": "pass", "robots-sitemap": "pass",
        "sitemap-present": "pass", "llms-txt": "pass", "img-alt": "pass", "next-image": "pass",
        "meta-in-head": "pass",   # htmlLimitedBots is set in next.config.ts
        "not-found": "pass",      # existence is checked before any Suspense boundary
    })
    ok(not [k for k, v in res["checks"].items() if v["status"] in ("fail", "warn")],
       "next-app-fixed has no fail/warn from source: generateMetadata({ params }) bodies are read")
    ok(res["facts"].get("brand", {}).get("value") == "YourBrand",
       "the brand is read from lib/site.ts, never from a `${BRAND}` template", str(res["facts"].get("brand")))
    ok(res["score"] == 10.0, "next-app-fixed scores 10.0 on its scored checks", str(res["score"]))

    print("\nvite-spa -- client-rendered shell")
    res = score(os.path.join(FIX, "vite-spa"))
    expect(res, "vite-spa", {"server-rendered": "fail", "title": "fail", "title-unique": "fail",
                             "img-alt": "fail", "not-found": "fail", "base-url": "na"})
    ok(res["checks"]["title-unique"]["class"] == "review",
       "SPA unique titles need prerendering, so they are a review item")
    ok(res["checks"]["server-rendered"]["class"] == "review", "prerendering is a review item")

    print("\n--serve + --url: the full local-server lifecycle")
    port = free_port()
    url = f"http://127.0.0.1:{port}"
    cmd = f'"{sys.executable}" -m http.server {port} --bind 127.0.0.1'
    res = score(os.path.join(FIX, "static-fixed"), "--serve", cmd, "--url", url)
    ok(len(res["pages"]) >= 3, "crawl reached all pages over HTTP", str(len(res["pages"])))
    ok(res["score"] == 10.0, "static-fixed over HTTP scores 10.0", str(res["score"]))
    ok(res["checks"]["not-found"]["status"] == "pass", "a real 404 is measured as pass")
    with socket.socket() as s:
        ok(s.connect_ex(("127.0.0.1", port)) != 0, "--serve stopped the server after the scan")

    print("\nua-site -- what only a running server can show")
    port = free_port()
    res = score(os.path.join(FIX, "ua-site"), "--serve", f'"{sys.executable}" server.py {port}',
                "--url", f"http://127.0.0.1:{port}")
    expect(res, "ua-site", {
        "sitemap-urls": "fail",      # /old-page is listed and redirects
        "links-internal": "warn",    # the homepage links to a 404
        "meta-in-head": "fail",      # two of six pages leave head tags in <body> for some crawler
        "not-found": "warn",         # /blog/<missing> answers 200 + noindex
        "host-canonical": "na",      # a local server has no host variants
        "canonical": "pass", "robots-groups": "pass", "snippet-eligible": "pass",
        "og-image": "pass",          # named on the production host, fetched from the server under test
    })
    ev = lambda cid: " ".join(res["checks"][cid]["evidence"])
    ok("/blog/streamed" in ev("meta-in-head") and "/blog/hello" not in ev("meta-in-head"),
       "a page whose head tags reach every crawler in <head> is not flagged; one that streams to everyone is",
       ev("meta-in-head"))
    partial = next((e for e in res["checks"]["meta-in-head"]["evidence"] if "/blog/partial" in e), "")
    ok("for OAI-SearchBot, ClaudeBot, PerplexityBot" in partial and "GPTBot" not in partial,
       "a page fixed for one AI crawler is still flagged for the others, by name", partial)
    ok("/old-page" in ev("sitemap-urls") and "redirects" in ev("sitemap-urls"), "a redirecting sitemap URL is named")
    ok("/dead-link" in ev("links-internal") and "404" in ev("links-internal"), "a broken link is named with its status")
    ok("200 + noindex" in ev("not-found"), "a section that answers 200 for a missing item is measured", ev("not-found"))
    ok("HTTP 200, image/png" in ev("og-image"), "the share image is loaded, not just declared", ev("og-image"))
    with socket.socket() as s:
        ok(s.connect_ex(("127.0.0.1", port)) != 0, "--serve stopped the ua-site server")

    print("\nprobe: the same URL as eight crawlers")
    port = free_port()
    server = subprocess.Popen([sys.executable, os.path.join(FIX, "ua-site", "server.py"), str(port)])
    try:
        for _ in range(50):
            with socket.socket() as s:
                if s.connect_ex(("127.0.0.1", port)) == 0:
                    break
            time.sleep(0.1)
        rows, blocked = scan.probe.bot_matrix(f"http://127.0.0.1:{port}/guarded")
        refused = {r["ua"] for r in rows if r["status"] == 403}
        ok(blocked is None and refused == {"gptbot", "oai-searchbot", "claudebot", "perplexity"},
           "bot_matrix sees the user agents the edge refuses", str(refused))
        ok(any(f.startswith("REFUSED") for f in scan.probe.bot_findings(rows)), "the refusal is reported as an edge block")
        ok({r["ua"] for r in scan.edge_refusals(rows)} == refused, "the scanner reads the same rows as an AI-crawler refusal")
        rows, _ = scan.probe.bot_matrix(f"http://127.0.0.1:{port}/blog/partial")
        late = {r["ua"] for r in rows if r["misplaced"]}
        ok("gptbot" not in late and "bingbot" not in late and "claudebot" in late and "browser" in late,
           "bot_matrix shows which crawlers get head tags in <body>", str(late))
        out = subprocess.run([sys.executable, PROBE, "bots", f"http://127.0.0.1:{port}/guarded"],
                             capture_output=True, text=True)
        ok(out.returncode == 0 and "REFUSED at the edge" in out.stdout, "`seo-probe.py bots` prints the verdict")
        out = subprocess.run([sys.executable, PROBE, "page", f"http://127.0.0.1:{port}/blog/streamed"],
                             capture_output=True, text=True)
        ok("Head tags outside <head> | title, meta description, canonical | ISSUE" in out.stdout,
           "`seo-probe.py page` reports head tags delivered in <body>")
        out = subprocess.run([sys.executable, PROBE, "preflight", f"http://127.0.0.1:{port}"], capture_output=True, text=True)
        ok(out.returncode == 0 and "Result: OK" in out.stdout, "preflight passes on a healthy origin")
        with tempfile.TemporaryDirectory() as keep:     # --out: the bytes a fix pack is built from
            for cmd, target in (("robots", ""), ("sitemap", ""), ("page", "/new-page")):
                subprocess.run([sys.executable, PROBE, cmd, f"http://127.0.0.1:{port}{target}", "--out", keep],
                               capture_output=True, text=True)
            saved = sorted(os.listdir(keep))
            urls = open(os.path.join(keep, "sitemap-urls.txt")).read() if "sitemap-urls.txt" in saved else ""
            ok(saved == ["_new_page.html", "robots.txt", "sitemap-urls.txt"] and urls.count("\n") == 4,
               "--out saves robots.txt, a page's HTML and the sitemap's URL list", str(saved))
    finally:
        server.terminate()
        server.wait(timeout=10)

    print("\nsave / compare")
    with tempfile.TemporaryDirectory() as tmp:
        base = os.path.join(tmp, "base.json")
        subprocess.run([sys.executable, SCAN, "score", os.path.join(FIX, "static-broken"), "--save", base],
                       capture_output=True, check=True)
        out = subprocess.run([sys.executable, SCAN, "score", os.path.join(FIX, "static-fixed"), "--compare", base],
                             capture_output=True, text=True, check=True).stdout
        ok("## Change since" in out and "-> 10.0 / 10" in out, "--compare reports the score change")

    print("\nunits: robots.txt (RFC 9309)")
    P = scan.probe
    g, _, pr = P.parse_robots("User-agent: *\nAllow: /\n\nUser-agent: GPTBot\nAllow: /\n\n"
                              "User-agent: *\nDisallow: /admin/\nDisallow: /api/\n")
    ok(P.robots_verdict(g, "Bingbot", "/admin/x")[0] == "blocked", "groups for the same user agent are merged")
    ok(P.robots_verdict(g, "GPTBot", "/admin/x")[0] == "allowed", "a named group replaces the * group")
    ok(P.shadowed_rules(g) == [("GPTBot", ["/admin/", "/api/"])], "the rules a named group drops are listed", str(P.shadowed_rules(g)))
    g, _, pr = P.parse_robots("User-Agent: *\nContent-Signal: search=yes,ai-train=no\nAllow: /\nCrawl-delay: 5\nClean-param: ref /x\n")
    ok(not pr and g.signals == [("content-signal", "search=yes,ai-train=no", 2)],
       "Content-Signal, Crawl-delay and Clean-param are extensions, not syntax errors", str(pr))
    g, _, pr = P.parse_robots("User-agent: a\nCrawl-delay: 5\nUser-agent: b\nDisallow: /x\n")
    ok(P.robots_verdict(g, "a", "/x")[0] == "blocked", "only a rule ends a run of User-agent lines")
    g, _, pr = P.parse_robots("User-agent: *\nNoindex: /old/\nDissallow: /x\n")
    ok(len(pr) == 2 and "Noindex" in pr[0][1], "robots.txt Noindex and a misspelt field are both reported", str(pr))
    g, _, _ = P.parse_robots("User-agent: Google\nDisallow: /\n")
    ok(P.robots_verdict(g, "Googlebot")[0] == "allowed", "a product token matches exactly, not by prefix")
    g, _, _ = P.parse_robots("User-agent: *\nDisallow: /a\nAllow: /a/b\nDisallow: /*.pdf$\n")
    ok(P.robots_verdict(g, "x", "/a/b/c")[0] == "allowed" and P.robots_verdict(g, "x", "/a/z")[0] == "blocked"
       and P.robots_verdict(g, "x", "/f.pdf")[0] == "blocked" and P.robots_verdict(g, "x", "/f.pdfx")[0] == "allowed",
       "longest match wins; * and $ are honoured")
    g, _, _ = P.parse_robots("User-agent: *\nDisallow: /admin/\n\nUser-agent: GPTBot\nDisallow: /\n")
    ok(P.shadowed_rules(g) == [], "a crawler that is blocked outright exposes nothing")

    print("\nunits: HTML parsing")
    x = P.parse_html("<!doctype html><title>Hi there page</title><h1>Head</h1><p>" + "word " * 30 + "</p>")
    ok(x.body_words == 31 and x.title == "Hi there page" and not x.misplaced_head_tags(),
       "a document without <body> tags still has its words counted", str(x.body_words))
    x = P.parse_html("<html><head><title>A</title></head><body><svg><title>icon</title></svg>"
                     "<noscript><img src=px.gif></noscript><p>hello world</p></body></html>")
    ok(len(x.titles) == 1 and x.images == [] and x.body_words == 2, "an <svg><title> and a <noscript> pixel are not the page")
    x = P.parse_html("<html><head></head><body><div id=root><template shadowrootmode=open><p>shadow text here</p>"
                     "</template></div><template><p>inert words</p></template></body></html>")
    ok(x.body_words == 3, "declarative shadow DOM is content; an inert <template> is not", str(x.body_words))
    x = P.parse_html("<html><head><title>T</title></head><body><div id='root'></div></body></html>")
    ok(P._render_check(x)[0].startswith("CLIENT-RENDERED"), "an empty mount point is client rendering")
    x = P.parse_html("<html><head><title>T</title></head><body><div id='main'><h1>Contact us</h1>"
                     "<p>Call the office on weekdays.</p></div></body></html>")
    ok(not P._render_check(x)[0].startswith("CLIENT-RENDERED"),
       "a short server-rendered page inside <div id=main> is not client rendering", P._render_check(x)[0])
    x = P.parse_html('<html><head><title>A</title></head><meta name="robots" content="noindex"><body><p>x</p></body></html>')
    ok(x.misplaced_head_tags() == [], "a head tag between </head> and <body> still belongs to the head")
    x = P.parse_html('<html><head><title>A</title><title>B</title><link rel=canonical href="https://a.com/1">'
                     '<link rel=canonical href="https://a.com/2"></head><body><p>x</p></body></html>')
    ok(len(x.duplicate_head_tags()) == 2, "conflicting titles and canonicals are reported", str(x.duplicate_head_tags()))

    print("\nunits: robots meta and X-Robots-Tag")
    flags = lambda html, hdr=None: P.robots_flags(P.parse_html(html), hdr or {})
    ok(flags('<head><meta name="robots" content="none"></head>')["noindex"], "`none` means noindex")
    ok(flags('<head><meta name="googlebot" content="noindex"></head>')["noindex"], "a googlebot meta counts")
    ok(flags('<head><meta name="robots" content="index, follow"><meta name="robots" content="noindex"></head>')["noindex"],
       "of two robots metas the most restrictive wins (Next.js streamed 404)")
    f = flags('<head><meta name="bingbot" content="noindex"></head>')
    ok(not f["noindex"] and f["noindex_bing_only"], "a Bing-only noindex is kept apart from Google's")
    ok(flags("<p>x</p>", {"x-robots-tag": "googlebot: noindex, nofollow"})["noindex"]
       and not flags("<p>x</p>", {"x-robots-tag": "otherbot: noindex"})["noindex"], "X-Robots-Tag scopes are respected")
    f = flags('<head><meta name="robots" content="max-snippet:0"></head>')
    ok(f["nosnippet"] and P.snippet_verdict(f)[0] == "BLOCKED", "max-snippet:0 blocks snippets and AI answers")
    ok(P.snippet_verdict(flags('<head><meta name="robots" content="max-snippet:-1"></head>'))[0] == "OK",
       "max-snippet:-1 is no restriction")
    import gzip
    ok(P._decode_body(gzip.compress(b"<html>hi</html>")[:-6], "gzip")[0].startswith(b"<html>"), "a truncated gzip body still decodes")
    ok(P._decode_body(b"xxxx", "br") == (b"", P._decode_body(b"xxxx", "br")[1]) and P._decode_body(b"xxxx", "br")[1],
       "a body that cannot be decoded is an error, never page content")

    print("\nunits: findings from measured rows")
    def rows(*specs):
        return [(v, st, hops, final, err, kind) for v, st, hops, final, err, kind in specs]
    one = "https://www.a.com/"
    ok(scan.host_canonical_finding(rows(("http://a.com/", 200, 1, one, None, None), ("http://www.a.com/", 200, 1, one, None, None),
                                        ("https://a.com/", 200, 1, one, None, None), ("https://www.a.com/", 200, 0, one, None, None)),
                                   "rendered").status == "pass", "four variants, one https origin, one hop: pass")
    ok(scan.host_canonical_finding(rows(("http://a.com/", 200, 0, "http://a.com/", None, None), ("https://a.com/", 200, 0, "https://a.com/", None, None),
                                        ("http://www.a.com/", 200, 1, one, None, None), ("https://www.a.com/", 200, 0, one, None, None)),
                                   "rendered").status == "fail", "http served without a redirect, split origins: fail")
    ok(scan.host_canonical_finding(rows(("http://a.com/", 200, 2, one, None, None), ("https://a.com/", 200, 1, one, None, None),
                                        ("http://www.a.com/", 200, 1, one, None, None), ("https://www.a.com/", 200, 0, one, None, None)),
                                   "rendered").status == "pass", "http -> https -> final host is two hops: still a pass")
    ok(scan.host_canonical_finding(rows(("http://a.com/", 200, 3, one, None, None), ("https://a.com/", 200, 1, one, None, None),
                                        ("http://www.a.com/", 200, 1, one, None, None), ("https://www.a.com/", 200, 0, one, None, None)),
                                   "rendered").status == "warn", "three hops is a redirect chain: warn")
    ok(scan.host_canonical_finding(rows(("http://a.com/", None, 0, "", "egress proxy refused", "policy"), ("https://a.com/", 200, 0, one, None, None)),
                                   "rendered").status == "unknown", "a variant blocked by this environment is unknown, never a finding")
    ok(scan.host_canonical_finding(None, "rendered").status == "na", "no host variants on a local server")
    home = scan.PageData("/", "/", 200, P.parse_html(
        '<html lang="en"><head><title>A perfectly ordinary title</title></head><body><h1>x</h1></body></html>'), {})
    def nf(top, sections):
        r = scan.Rendered("url:http://127.0.0.1:1")
        r.pages, r.not_found, r.section_404, r.robots, r.sitemap, r.llms = [home], (top, "probe"), sections, False, False, False
        return scan.eval_pages(r.pages, r)["not-found"].status
    ok(nf(404, [("/blog/x", 404, False)]) == "pass" and nf(404, [("/blog/x", 200, True)]) == "warn"
       and nf(404, [("/blog/x", 200, False)]) == "fail" and nf(200, []) == "fail",
       "not-found: 404 everywhere passes, 200+noindex warns, a bare 200 fails")
    r = scan.Rendered("url:https://a.com"); r.pages, r.robots, r.sitemap, r.llms, r.not_found = [home], ("User-agent: *\nAllow: /\n", "robots.txt"), False, False, (404, "")
    r.bots = [{"ua": "browser", "status": 200, "kind": None}, {"ua": "oai-searchbot", "status": 403, "kind": None}]
    F = scan.eval_pages(r.pages, r)
    ok(F["ai-crawlers"].status == "warn" and "oai-searchbot" in F["ai-crawlers"].evidence[0],
       "robots.txt allows the crawler but the edge refuses it: ai-crawlers warns")
    r = scan.Rendered("url:https://a.com"); r.live = True
    r.pages = [home]; r.sitemap = ([("https://a.com/", None), ("https://other.example.org/", None)], "sitemap.xml")
    f = scan.sitemap_urls_finding(r, "rendered")
    ok(f.status == "fail" and "another host" in f.evidence[0] and len(f.evidence) == 1,
       "a sitemap entry on another host is reported as such, never matched to this site by its path", str(f.evidence))
    share = scan.PageData("/", "/", 200, P.parse_html(
        '<html lang="en"><head><title>A perfectly ordinary title</title>'
        '<meta property="og:image" content="https://a.com/og.png"></head><body><h1>x</h1></body></html>'), {})
    def og(state):
        r = scan.Rendered("url:https://a.com")
        r.pages, r.robots, r.sitemap, r.llms, r.not_found, r.og_image = [share], False, False, False, (404, ""), state
        return scan.eval_pages(r.pages, r)["og-image"]
    ok(og(("https://a.com/og.png", False, "HTTP 404")).status == "fail"
       and og(("https://a.com/og.png", False, "HTTP 200 but Content-Type is text/html, not an image")).status == "fail"
       and og(("https://a.com/og.png", True, "HTTP 200, image/png")).status == "pass"
       and og(None).status == "pass",
       "og-image: a 404 or an HTML answer fails, a loaded image passes, an unverified one is not a finding")
    overall, _ = scan.score_of({"title": scan.Finding("pass"), "llms-txt": scan.Finding("fail")})
    ok(overall == 10.0, "an advisory check never lowers the score", str(overall))

    print("\nunits: scanner helpers")
    groups, _, _ = scan.probe.parse_robots(
        "User-agent: *\nDisallow: /\n\nUser-agent: OAI-SearchBot\nUser-agent: PerplexityBot\nAllow: /\n")
    ok(scan.probe.robots_verdict(groups, "PerplexityBot")[0] == "allowed"
       and scan.probe.robots_verdict(groups, "OAI-SearchBot")[0] == "allowed"
       and scan.probe.robots_verdict(groups, "Googlebot")[0] == "blocked",
       "consecutive User-agent lines form one group (the playbook's robots.txt relies on it)")
    ok(not scan.good_site_url("https://shop.example") and not scan.good_site_url("http://localhost:3000")
       and scan.good_site_url("https://yourbrand.com"), "reserved and local hosts are never a production URL")
    keys = scan.top_level_keys("{ title: { default: 'A', template: '%s | B' }, description: 'x, y', ...rest }")
    ok(set(keys) == {"title", "description", "..."}, "JS object keys parse at depth 1 only", str(keys))
    ok(scan.literal("'x, y'") == "x, y" and scan.literal("`a ${b}`") is None, "string literals vs computed values")
    ok(scan.sitemap_lastmod_finding([("https://a.com/x", None)] * 3, "s", "rendered").status == "pass",
       "an omitted lastmod passes (the playbook's honest option)")
    ok(scan.sitemap_lastmod_finding([("https://a.com/x", "2026-01-01")] * 3, "s", "rendered").status == "warn",
       "identical lastmod on every URL warns (build-time stamps)")
    out = subprocess.run([sys.executable, SCAN, "len", "x" * 60, "y" * 150], capture_output=True, text=True).stdout
    ok("| 60 | fits | short |" in out and "| 150 | long | fits |" in out, "len reports the title/description bands")
    svg = os.path.join(FIX, "static-fixed", "img", "team.svg")
    ok(scan.image_size(svg) == (640, 360), "imgsize reads SVG dimensions")
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as fh:
        import struct
        import zlib
        raw = b"\x00" + b"\x00\x00\x00" * 3
        chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 3, 1, 8, 2, 0, 0, 0))
                 + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    ok(scan.image_size(fh.name) == (3, 1), "imgsize reads PNG dimensions")
    os.unlink(fh.name)

    print(f"\n{passed} passed, {len(failures)} failed")
    for f in failures:
        print(f"  - {f}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
