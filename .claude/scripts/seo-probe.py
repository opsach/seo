#!/usr/bin/env python3
"""
seo-probe -- deterministic SEO/GEO evidence collector for the seo-geo-consultant
plugin.

Why this exists: an SEO audit is only worth what its evidence is worth. Fetching a
page through a markdown-converting tool destroys exactly the things an audit is
about -- <title>, meta description, canonical, hreflang, og:*, JSON-LD, status
codes, redirect chains, and whether the body is an empty SPA shell. This script
fetches raw bytes and reports observed facts, so every finding can cite a value
that was actually measured.

Standard library only. No install step. Honours HTTPS_PROXY / SSL_CERT_FILE.

Usage:
  seo-probe.py preflight <url>              connectivity + fetchability diagnosis
  seo-probe.py page <url> [--ua NAME]       SEO facts for one page
  seo-probe.py bots <url>                   the same URL under eight user agents (the
                                            probe's own, a browser, six crawlers): edge
                                            blocks, cloaking, misplaced head tags
  seo-probe.py redirects <domain>           canonicalisation + soft-404 matrix
  seo-probe.py robots <origin>              robots.txt + per-crawler verdicts
  seo-probe.py sitemap <url> [-n N]         sitemap parse + URL sample
  seo-probe.py site <origin> [-n N]         full evidence pack (all of the above)

Options:
  --json              machine-readable output instead of markdown (page)
  --ua NAME           user agent: default | browser | googlebot | bingbot | gptbot |
                      oai-searchbot | claudebot | perplexity | <raw string>
  --timeout SECONDS   per-request timeout (default 20)
  --out DIR           also save what was fetched to DIR: the page's raw HTML (page),
                      robots.txt (robots), the sitemap's URL list (sitemap)
  -n, --pages N       how many sitemap URLs to sample (default 5, max 25)

Exit codes:
  0  ok
  3  blocked by network/egress policy (proxy refused the connection)
  4  blocked by the target site (bot protection, 401/403/429 from the origin)
  5  target unreachable or failing (DNS, TLS, timeout, 5xx, undecodable body)
  6  usage error
"""

from __future__ import annotations

import argparse
import json
import os
import re
import socket
import ssl
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from html.parser import HTMLParser

VERSION = "2.0"

DEFAULT_UA = f"Mozilla/5.0 (compatible; seo-probe/{VERSION}; +https://github.com/opsach/seo)"
UA_PRESETS = {
    "default": DEFAULT_UA,
    "browser": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "bingbot": "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)",
    "gptbot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.1; +https://openai.com/gptbot",
    "oai-searchbot": ("Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.0; "
                      "+https://openai.com/searchbot"),
    "claudebot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)",
    "perplexity": ("Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; "
                   "+https://perplexity.ai/perplexitybot)"),
}
# The crawlers `bots` compares. Order matters: the first two are the baseline.
BOT_MATRIX = ["default", "browser", "googlebot", "bingbot", "gptbot", "oai-searchbot", "claudebot", "perplexity"]

# Crawlers whose robots.txt access we report on.
#   search      -- classic search indexing
#   ai-search   -- builds the index an AI assistant cites from
#   ai-user     -- fetches a page live because a person asked the assistant
#   ai-training -- collects model-training data (a licensing decision, never scored)
CRAWLERS = [
    ("Googlebot", "search"),
    ("Bingbot", "search"),
    ("Applebot", "search"),
    ("OAI-SearchBot", "ai-search"),
    ("Claude-SearchBot", "ai-search"),
    ("PerplexityBot", "ai-search"),
    ("ChatGPT-User", "ai-user"),
    ("Claude-User", "ai-user"),
    ("Perplexity-User", "ai-user"),
    ("MistralAI-User", "ai-user"),
    ("DuckAssistBot", "ai-user"),
    ("Meta-ExternalFetcher", "ai-user"),
    ("GPTBot", "ai-training"),
    ("ClaudeBot", "ai-training"),
    ("Google-Extended", "ai-training"),
    ("Applebot-Extended", "ai-training"),
    ("Amazonbot", "ai-training"),
    ("meta-externalagent", "ai-training"),
    ("Bytespider", "ai-training"),
    ("CCBot", "ai-training"),
]
# What a robots.txt verdict does and does not mean for specific tokens. Vendor
# documentation as read in December 2026 -- see geo-optimization.md for sources.
CRAWLER_NOTES = {
    "ChatGPT-User": "OpenAI: user-initiated, so \"robots.txt rules may not apply\" -- a block here is a statement of intent",
    "Perplexity-User": "Perplexity: user-initiated, \"generally ignores robots.txt rules\"",
    "Google-Extended": "a control token, not a crawler: governs Gemini training/grounding only -- "
                       "it does not affect Google Search, AI Overviews or AI Mode",
    "Applebot-Extended": "a control token: governs Apple's model training only, not Applebot's search crawling",
}

SHELL_ROOT_IDS = {"root", "app", "__next", "__nuxt", "main", "svelte"}
# Tags whose content is never visible page copy.
SKIP_TAGS = {"script", "style", "noscript", "svg"}
# Tags that may appear before the body starts without starting it.
HEAD_TAGS = {"html", "head", "title", "meta", "link", "base", "script", "style", "noscript", "template"}


# --------------------------------------------------------------------------
# Fetching
# --------------------------------------------------------------------------


class Hop:
    def __init__(self, url, status, location, elapsed):
        self.url = url
        self.status = status
        self.location = location
        self.elapsed = elapsed

    def as_dict(self):
        return {
            "url": self.url,
            "status": self.status,
            "location": self.location,
            "elapsed_ms": round(self.elapsed * 1000),
        }


class Result:
    def __init__(self, url):
        self.requested_url = url
        self.final_url = url
        self.status = None
        self.headers = {}
        self.body = b""
        self.chain = []
        self.ttfb = None         # the hop that returned the document, not the first redirect
        self.total = None
        self.truncated = False
        self.error = None
        self.error_kind = None  # policy | site | network | http

    @property
    def ok(self):
        return self.error is None and self.status is not None

    @property
    def text(self):
        charset = None
        ctype = self.headers.get("content-type", "")
        m = re.search(r"charset=([\w\-]+)", ctype, re.I)
        if m:
            charset = m.group(1)
        if not charset:
            m = re.search(rb'<meta[^>]+charset=["\']?([\w\-]+)', self.body[:4096], re.I)
            if m:
                charset = m.group(1).decode("ascii", "ignore")
        for enc in filter(None, [charset, "utf-8", "latin-1"]):
            try:
                return self.body.decode(enc, "strict")
            except (UnicodeDecodeError, LookupError):
                continue
        return self.body.decode("utf-8", "replace")

    def as_dict(self):
        return {
            "requested_url": self.requested_url,
            "final_url": self.final_url,
            "status": self.status,
            "ttfb_ms": round(self.ttfb * 1000) if self.ttfb is not None else None,
            "total_ms": round(self.total * 1000) if self.total is not None else None,
            "bytes": len(self.body),
            "chain": [h.as_dict() for h in self.chain],
            "headers": self.headers,
            "error": self.error,
            "error_kind": self.error_kind,
        }


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENERS = {}
_LOOPBACK = ("localhost", "127.0.0.1", "::1", "0.0.0.0")


def _opener(direct=False):
    """One opener per route. `direct` skips the proxy: a local dev server is never
    behind the egress proxy, and routing localhost through it would turn a working
    local build into a false "blocked by network policy"."""
    if direct not in _OPENERS:
        ctx = ssl.create_default_context()
        handlers = [_NoRedirect(), urllib.request.HTTPSHandler(context=ctx)]
        handlers.append(urllib.request.ProxyHandler({} if direct else None))  # None reads *_proxy env vars
        _OPENERS[direct] = urllib.request.build_opener(*handlers)
    return _OPENERS[direct]


def _is_loopback(url):
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return host in _LOOPBACK or host.startswith("127.") or host.endswith(".localhost")


def _classify(exc, url):
    """Turn a fetch exception into (message, kind). Kind drives the exit code."""
    text = str(exc)
    if isinstance(exc, urllib.error.HTTPError):
        if exc.code in (403, 401) and "CONNECT" in text.upper():
            return (f"HTTP {exc.code} from proxy on CONNECT", "policy")
        return (f"HTTP {exc.code} {exc.reason}", "http")
    if isinstance(exc, urllib.error.URLError):
        reason = exc.reason
        low = str(reason).lower()
        # The agent/egress proxy refuses tunnels to hosts outside the allowlist.
        if "tunnel connection failed" in low or "cannot connect to proxy" in low:
            code = re.search(r"\b(40[37])\b", low)
            if code:
                return (
                    f"egress proxy refused CONNECT to {url} ({code.group(1)})",
                    "policy",
                )
            return (f"egress proxy refused CONNECT to {url}", "policy")
        if isinstance(reason, socket.gaierror) or "name or service not known" in low:
            return (f"DNS lookup failed for {url}", "network")
        if "certificate" in low or "ssl" in low:
            return (f"TLS failure: {reason}", "network")
        if "timed out" in low:
            return (f"connection timed out: {reason}", "network")
        return (f"{reason}", "network")
    if isinstance(exc, socket.timeout):
        return ("request timed out", "network")
    return (text, "network")


_PROXY_DENY_MARKERS = (
    "host not in allowlist",
    "not in the allowlist",
    "network egress settings",
    "blocked by network policy",
)


def _is_proxy_denial(headers, body):
    """True when a 403/429 came from the egress proxy rather than the origin.

    The proxy tunnels https://, so a refused CONNECT surfaces as a URLError and is
    caught by _classify. Plaintext http:// has no tunnel to refuse, so the proxy
    answers with an ordinary 403 whose body is the denial notice. Parsing that as
    the origin's response turns an environment permission into fabricated findings
    about the client's site -- a missing title, zero words, no JSON-LD.
    """
    if headers.get("x-deny-reason"):
        return True
    low = body.lower()
    return any(m in low for m in _PROXY_DENY_MARKERS)


def _headers_dict(headers):
    """Lower-cased header map that keeps repeated headers instead of the last one.
    X-Robots-Tag lines are joined with a newline: each line has its own scope."""
    out = {}
    for key in headers.keys():
        low = key.lower()
        if low in out:
            continue
        values = headers.get_all(key) or []
        out[low] = ("\n" if low == "x-robots-tag" else ", ").join(values)
    return out


def _decode_body(raw, encoding):
    """(bytes, error). A body this script cannot decode is an error, never page content:
    parsing compressed bytes as HTML would report a missing title and zero words for a
    page that has both."""
    enc = (encoding or "").strip().lower()
    if enc in ("", "identity"):
        return raw, None
    if enc in ("gzip", "x-gzip"):
        try:
            # decompressobj tolerates a body cut off at max_bytes; gzip.decompress does not.
            return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(raw), None
        except zlib.error as exc:
            return b"", f"gzip body could not be decompressed ({exc})"
    if enc == "deflate":
        for wbits in (zlib.MAX_WBITS, -zlib.MAX_WBITS):
            try:
                return zlib.decompressobj(wbits).decompress(raw), None
            except zlib.error:
                continue
        return b"", "deflate body could not be decompressed"
    return b"", (f"the server answered with Content-Encoding: {enc}, which was not requested and "
                 "cannot be decoded here -- the body was not read, so nothing about the page is known")


def fetch(url, ua=DEFAULT_UA, timeout=20, method="GET", max_redirects=10, max_bytes=3_000_000):
    """Fetch a URL, following redirects manually so the whole chain is evidence."""
    res = Result(url)
    current = url
    started = time.monotonic()
    for _ in range(max_redirects + 1):
        hop_start = time.monotonic()
        req = urllib.request.Request(current, method=method)
        req.add_header("User-Agent", ua)
        req.add_header("Accept", "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8")
        req.add_header("Accept-Encoding", "gzip, deflate")
        req.add_header("Accept-Language", "en-US,en;q=0.9")
        try:
            resp = _opener(_is_loopback(current)).open(req, timeout=timeout)
            status, headers, stream = resp.status, resp.headers, resp
        except urllib.error.HTTPError as exc:
            status, headers, stream = exc.code, exc.headers, exc
        except Exception as exc:  # noqa: BLE001 - classified below
            res.error, res.error_kind = _classify(exc, current)
            res.final_url = current
            res.total = time.monotonic() - started
            return res

        elapsed = time.monotonic() - hop_start
        location = headers.get("Location")
        res.chain.append(Hop(current, status, location, elapsed))

        if status in (301, 302, 303, 307, 308) and location:
            nxt = urllib.parse.urljoin(current, location)
            if nxt == current:
                res.error, res.error_kind = ("redirect loop", "http")
                break
            current = nxt
            try:
                stream.read(0)
                stream.close()
            except Exception:  # noqa: BLE001
                pass
            continue

        try:
            raw = stream.read(max_bytes)
        except Exception as exc:  # noqa: BLE001 - a connection cut mid-body
            res.status = status
            res.final_url = current
            res.error, res.error_kind = (f"connection failed while reading the body: {exc}", "network")
            break
        res.truncated = len(raw) >= max_bytes
        res.status = status
        res.headers = _headers_dict(headers)
        res.final_url = current
        res.ttfb = elapsed
        body, problem = _decode_body(raw, headers.get("Content-Encoding", ""))
        res.body = body
        if problem:
            res.error, res.error_kind = (problem, "http")
        break
    else:
        res.error, res.error_kind = ("too many redirects", "http")

    res.total = time.monotonic() - started
    if res.status in (403, 429) and res.error is None:
        head = res.body[:4000].decode("utf-8", "ignore")
        # Proxy denial first: it must never be mistaken for the origin answering.
        if _is_proxy_denial(res.headers, head):
            host = urllib.parse.urlsplit(res.final_url or url).hostname or url
            reason = res.headers.get("x-deny-reason", "host not in allowlist")
            res.error = f"egress proxy refused {host} (HTTP {res.status}, {reason})"
            res.error_kind = "policy"
            res.body = b""
            return res
        blob = (head + json.dumps(res.headers)).lower()
        if any(m in blob for m in ("cloudflare", "captcha", "just a moment", "akamai", "perimeterx", "datadome")):
            res.error_kind = "site"
    return res


# --------------------------------------------------------------------------
# HTML parsing
# --------------------------------------------------------------------------


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.titles = []         # {"text", "in_body"} -- every <title>, in document order
        self.metas = []          # (name_or_property, content)
        self.meta_in_body = []   # parallel to metas: was the tag outside <head>?
        self.links = []          # dict(rel, href, hreflang, in_body)
        self.headings = []       # [level, text, text_run_index]
        self.images = []         # dict(src, alt, width, height, loading, ...)
        self.anchors = []        # dict(href, rel, text)
        self.scripts = []        # dict(src, async, defer, type, in_head)
        self.jsonld_raw = []
        self.html_lang = None
        self.body_words = 0
        self.shell_roots = []    # ids of likely SPA mount points
        self.shell_words = {}    # id -> words of text inside that mount point
        self.script_count = 0
        self.inline_script_bytes = 0
        self.stylesheet_count = 0
        self.has_body = False    # an explicit <body> tag was seen
        self.in_body = False     # parsing has passed the head
        self._skip_depth = 0
        self._template_stack = []
        self._in_title = False
        self._title_buf = []
        self._title_in_body = False
        self._in_jsonld = False
        self._in_script = False
        self._jsonld_buf = []
        self._heading_level = None
        self._heading_buf = []
        self._anchor_buf = None
        self._div_depth = 0
        self._open_shells = []   # (id, div depth when opened, body_words before)
        self._text_runs = []     # words per text node, for section analysis

    # -- helpers ---------------------------------------------------------
    def _attrs(self, attrs):
        return {k.lower(): (v or "") for k, v in attrs}

    # -- tags ------------------------------------------------------------
    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        a = self._attrs(attrs)
        if tag == "template":
            # A declarative shadow root is rendered content; any other <template> is inert.
            inert = not ("shadowrootmode" in a or "shadowroot" in a)
            self._template_stack.append(inert)
            if inert:
                self._skip_depth += 1
            return
        if tag in SKIP_TAGS:
            if tag == "script" and not self._skip_depth:
                kind = a.get("type", "").lower()
                self.script_count += 1
                self.scripts.append({"src": a.get("src", ""), "async": "async" in a, "defer": "defer" in a,
                                     "nomodule": "nomodule" in a, "type": kind, "in_head": not self.in_body})
                self._in_script = True
                if kind == "application/ld+json":
                    self._in_jsonld = True
                    self._jsonld_buf = []
            self._skip_depth += 1
            return
        if self._skip_depth:
            return  # markup inside <noscript>, an inert <template> or <svg> is not the page
        if tag == "body":
            self.has_body = True
            self.in_body = True
        elif tag not in HEAD_TAGS:
            self.in_body = True  # <body> may be omitted: the first flow element starts it

        if tag == "html":
            self.html_lang = a.get("lang") or None
        elif tag == "title":
            self._in_title = True
            self._title_buf = []
            self._title_in_body = self.in_body
        elif tag == "meta":
            key = a.get("name") or a.get("property") or a.get("http-equiv")
            if key:
                self.metas.append((key.lower(), a.get("content", "")))
                self.meta_in_body.append(self.in_body)
        elif tag == "link":
            rel = a.get("rel", "").lower()
            if rel:
                self.links.append({"rel": rel, "href": a.get("href", ""), "hreflang": a.get("hreflang", ""),
                                   "in_body": self.in_body})
            if "stylesheet" in rel:
                self.stylesheet_count += 1
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._heading_level = int(tag[1])
            self._heading_buf = []
            self.headings.append([self._heading_level, "", len(self._text_runs)])
        elif tag == "img":
            self.images.append(
                {
                    "src": a.get("src", "") or a.get("data-src", ""),
                    "alt": a.get("alt"),
                    "width": a.get("width", ""),
                    "height": a.get("height", ""),
                    "loading": a.get("loading", "").lower(),
                    "fetchpriority": a.get("fetchpriority", "").lower(),
                    "style": a.get("style", ""),
                    "fill": a.get("data-nimg", "") == "fill",
                }
            )
        elif tag == "a":
            self._anchor_buf = {"href": a.get("href", ""), "rel": a.get("rel", "").lower(), "text": ""}
        elif tag == "div":
            self._div_depth += 1
            if a.get("id", "").lower() in SHELL_ROOT_IDS:
                self.shell_roots.append(a["id"])
                self._open_shells.append((a["id"], self._div_depth, self.body_words))

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag == "template":
            if self._template_stack and self._template_stack.pop():
                self._skip_depth = max(0, self._skip_depth - 1)
            return
        if tag in SKIP_TAGS:
            if tag == "script" and self._in_script:
                if self._in_jsonld:
                    self.jsonld_raw.append("".join(self._jsonld_buf))
                    self._in_jsonld = False
                self._in_script = False
            self._skip_depth = max(0, self._skip_depth - 1)
            return
        if self._skip_depth:
            return
        if tag == "title" and self._in_title:
            self._in_title = False
            self.titles.append({"text": " ".join("".join(self._title_buf).split()), "in_body": self._title_in_body})
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self.headings and self._heading_level:
            self.headings[-1][1] = " ".join("".join(self._heading_buf).split())
            self._heading_level = None
        elif tag == "a" and self._anchor_buf is not None:
            self._anchor_buf["text"] = " ".join(self._anchor_buf["text"].split())
            self.anchors.append(self._anchor_buf)
            self._anchor_buf = None
        elif tag == "div":
            while self._open_shells and self._open_shells[-1][1] >= self._div_depth:
                shell_id, _, before = self._open_shells.pop()
                self.shell_words[shell_id] = self.body_words - before
            self._div_depth = max(0, self._div_depth - 1)

    def handle_data(self, data):
        if self._in_jsonld:
            self._jsonld_buf.append(data)
            self.inline_script_bytes += len(data)
            return
        if self._skip_depth:
            if self._in_script:
                self.inline_script_bytes += len(data)
            return
        if self._in_title:
            self._title_buf.append(data)
            return
        words = len(data.split())
        if not words:
            return
        self.in_body = True  # text outside any head element is body content
        if self._heading_level:
            self._heading_buf.append(data)
        if self._anchor_buf is not None:
            self._anchor_buf["text"] += data
        self.body_words += words
        self._text_runs.append(words)

    def close(self):
        super().close()
        if self._in_title:  # an unterminated <title> still names the page
            self._in_title = False
            self.titles.append({"text": " ".join("".join(self._title_buf).split()), "in_body": self._title_in_body})
        while self._open_shells:  # mount points never closed: everything after them is inside
            shell_id, _, before = self._open_shells.pop()
            self.shell_words.setdefault(shell_id, self.body_words - before)

    # -- derived ---------------------------------------------------------
    @property
    def title(self):
        return next((t["text"] for t in self.titles if t["text"]), "")

    def meta(self, key):
        key = key.lower()
        for k, v in self.metas:
            if k == key:
                return v
        return None

    def meta_all(self, key):
        key = key.lower()
        return [v for k, v in self.metas if k == key]

    def link_href(self, rel):
        for l in self.links:
            if rel in l["rel"].split():
                return l["href"]
        return None

    def link_hrefs(self, rel):
        return [l["href"] for l in self.links if rel in l["rel"].split()]

    def misplaced_head_tags(self):
        """Head-only tags that exist ONLY outside <head>. Search engines read
        rel=canonical and the robots meta from the head; a crawler that does not run
        JavaScript never sees a framework move them there."""
        out = []
        if self.titles and all(t["in_body"] for t in self.titles if t["text"]) and any(t["text"] for t in self.titles):
            out.append("title")
        for label, key in (("meta description", "description"), ("meta robots", "robots")):
            where = [b for (k, _), b in zip(self.metas, self.meta_in_body) if k == key]
            if where and all(where):
                out.append(label)
        canon = [l["in_body"] for l in self.links if "canonical" in l["rel"].split()]
        if canon and all(canon):
            out.append("canonical")
        return out

    def duplicate_head_tags(self):
        """Tags a page should carry once, found more than once with different values."""
        out = []
        titles = [t["text"] for t in self.titles if t["text"]]
        if len(set(titles)) > 1:
            out.append(f"{len(titles)} <title> tags with different text")
        elif len(titles) > 1:
            out.append(f"{len(titles)} identical <title> tags")
        descs = [d.strip() for d in self.meta_all("description") if d.strip()]
        if len(set(descs)) > 1:
            out.append(f"{len(descs)} meta descriptions with different text")
        canon = {c.strip() for c in self.link_hrefs("canonical") if c.strip()}
        if len(canon) > 1:
            out.append(f"{len(canon)} conflicting canonicals ({', '.join(sorted(canon)[:3])})")
        return out

    def shell_inside_words(self):
        """Words of text inside the emptiest SPA mount point, or None when there is none."""
        if not self.shell_roots:
            return None
        counts = dict(self.shell_words)
        for shell_id, _, before in self._open_shells:
            counts.setdefault(shell_id, self.body_words - before)
        return min(counts.values()) if counts else None

    def blocking_scripts(self):
        """External scripts in <head> that block parsing (no async, defer or type=module)."""
        return [s["src"] for s in self.scripts
                if s["in_head"] and s["src"] and not s["async"] and not s["defer"] and not s["nomodule"]
                and s["type"] in ("", "text/javascript", "application/javascript")]

    def section_word_counts(self):
        """Words between consecutive headings."""
        if not self.headings:
            return []
        out = []
        bounds = [h[2] for h in self.headings] + [len(self._text_runs)]
        for i in range(len(self.headings)):
            out.append(sum(self._text_runs[bounds[i]: bounds[i + 1]]))
        return out

    def jsonld(self):
        """Return (blocks, errors) where each block is (types, raw_len)."""
        blocks, errors = [], []
        for i, raw in enumerate(self.jsonld_raw):
            raw = raw.strip()
            if not raw:
                errors.append((i + 1, "empty <script type=application/ld+json> block"))
                continue
            try:
                data = json.loads(raw)
            except json.JSONDecodeError as exc:
                errors.append((i + 1, f"invalid JSON: {exc.msg} (line {exc.lineno}, col {exc.colno})"))
                continue
            blocks.append((sorted(set(_collect_types(data))), len(raw)))
        return blocks, errors

    def jsonld_nodes(self):
        """Every typed object in every parseable JSON-LD block, flattened."""
        nodes = []
        for raw in self.jsonld_raw:
            try:
                _collect_nodes(json.loads(raw.strip()), nodes)
            except ValueError:
                continue
        return nodes


def parse_html(text):
    """Feed text to a PageParser and return it. Malformed HTML is itself evidence."""
    parser = PageParser()
    try:
        parser.feed(text)
        parser.close()
    except Exception:  # noqa: BLE001
        pass
    return parser


def _collect_types(node, acc=None):
    acc = [] if acc is None else acc
    if isinstance(node, dict):
        t = node.get("@type")
        if isinstance(t, str):
            acc.append(t)
        elif isinstance(t, list):
            acc.extend(x for x in t if isinstance(x, str))
        for v in node.values():
            _collect_types(v, acc)
    elif isinstance(node, list):
        for v in node:
            _collect_types(v, acc)
    return acc


def _collect_nodes(node, acc):
    if isinstance(node, dict):
        if "@type" in node:
            acc.append(node)
        for v in node.values():
            _collect_nodes(v, acc)
    elif isinstance(node, list):
        for v in node:
            _collect_nodes(v, acc)


def node_types(node):
    t = node.get("@type")
    return [t] if isinstance(t, str) else [x for x in (t or []) if isinstance(x, str)]


# --------------------------------------------------------------------------
# Robots meta / X-Robots-Tag
# --------------------------------------------------------------------------

_VALUE_DIRECTIVES = ("max-snippet", "max-image-preview", "max-video-preview", "unavailable_after")
_SCOPED_BOTS = ("googlebot", "bingbot")


def _split_directives(content):
    return [t.strip().lower() for t in re.split(r"[,\n]", content or "") if t.strip()]


def robots_flags(parser, headers=None):
    """Every robots signal on a page, merged: all <meta name="robots">, the
    bot-specific metas, and each X-Robots-Tag header line.

    Several robots metas combine to the most restrictive rule, `none` means
    `noindex, nofollow`, and a crawler-scoped rule (`<meta name="googlebot">`,
    `X-Robots-Tag: googlebot: noindex`) binds that crawler only.
    """
    scopes = {"*": set()}
    for bot in _SCOPED_BOTS:
        scopes[bot] = set()
    raw = []
    for name in ("robots",) + _SCOPED_BOTS:
        for content in parser.meta_all(name):
            raw.append(f'<meta name="{name}" content="{content}">')
            scopes["*" if name == "robots" else name].update(_split_directives(content))
    for line in ((headers or {}).get("x-robots-tag") or "").split("\n"):
        line = line.strip()
        if not line:
            continue
        raw.append(f"X-Robots-Tag: {line}")
        scope = "*"
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if m and m.group(1).lower() not in _VALUE_DIRECTIVES:
            scope, line = m.group(1).lower(), m.group(2)
        scopes.setdefault(scope, set()).update(_split_directives(line))

    def has(token, *names):
        return any(token in scopes.get(n, ()) for n in names)

    def blocked_for(*names):
        return has("noindex", *names) or has("none", *names)

    def max_snippet(*names):
        values = []
        for n in names:
            for t in scopes.get(n, ()):
                m = re.match(r"^max-snippet\s*:\s*(-?\d+)$", t)
                if m:
                    values.append(int(m.group(1)))
        return min(values) if values else None

    snippet = max_snippet("*", "googlebot")
    return {
        "raw": raw,
        "noindex": blocked_for("*", "googlebot"),          # what Google will do
        "noindex_bing_only": blocked_for("bingbot") and not blocked_for("*", "googlebot"),
        "nofollow": has("nofollow", "*", "googlebot") or has("none", "*", "googlebot"),
        "nosnippet": has("nosnippet", "*", "googlebot") or snippet == 0,
        "max_snippet": snippet,
        "noarchive": has("noarchive", "*", "bingbot"),
        "nocache": has("nocache", "*", "bingbot"),
        "noimageindex": has("noimageindex", "*", "googlebot"),
        "other_scopes": sorted(s for s in scopes if s not in ("*",) + _SCOPED_BOTS and scopes[s]),
    }


def snippet_verdict(flags):
    """(label, explanation) for whether search and AI answers may quote the page."""
    if flags["nosnippet"]:
        why = "max-snippet:0" if flags["max_snippet"] == 0 and "nosnippet" not in " ".join(flags["raw"]).lower() \
            else "nosnippet"
        return ("BLOCKED", f"`{why}`: Google shows no text snippet and cannot use the page as a source in "
                           "AI Overviews or AI Mode")
    if flags["noarchive"]:
        return ("LIMITED", "`noarchive`: Bing keeps the page out of Copilot answers and grounding")
    if flags["nocache"]:
        return ("LIMITED", "`nocache`: Bing limits Copilot to the URL, title and snippet")
    if flags["max_snippet"] is not None and 0 < flags["max_snippet"] < 50:
        return ("LIMITED", f"`max-snippet:{flags['max_snippet']}` caps quoted text at "
                           f"{flags['max_snippet']} characters")
    return ("OK", "no snippet restriction")


# --------------------------------------------------------------------------
# hreflang, canonical, links
# --------------------------------------------------------------------------

_HREFLANG_RX = re.compile(r"^(x-default|[a-z]{2,3}(-[a-z]{4})?(-([a-z]{2}|\d{3}))?)$", re.I)


def _same_page(a, b):
    """Do two absolute URLs name the same page (ignoring fragment, trailing slash, index.html)?
    When either side is a local server the host is ignored: a local build's canonical
    and hreflang name the production host, and that is correct."""
    local = _is_loopback(a) or _is_loopback(b)

    def key(u):
        s = urllib.parse.urlsplit(u)
        path = re.sub(r"/index\.html?$", "/", s.path or "/")
        host = "" if local else s.netloc.lower().removeprefix("www.")
        return (host, path.rstrip("/") or "/", s.query)
    return key(a) == key(b)


def hreflang_issues(parser, page_url):
    """Problems with a page's own hreflang annotations (what one page can show).
    Returns (alternates, issues). Reciprocity needs the other pages; see return_links."""
    alts = [(l["hreflang"].strip(), l["href"].strip()) for l in parser.links
            if "alternate" in l["rel"].split() and l["hreflang"].strip()]
    issues = []
    if not alts:
        return alts, issues
    for code, href in alts:
        if not _HREFLANG_RX.match(code):
            issues.append(f"invalid hreflang value {code!r} (use ISO 639-1 language, optional ISO 3166-1 region)")
        elif "_" in code:
            issues.append(f"hreflang {code!r} uses an underscore; the separator is a hyphen")
        if href and not re.match(r"^https?://", href, re.I):
            issues.append(f"hreflang {code} href is not absolute: {href}")
    codes = [c.lower() for c, _ in alts]
    for code in sorted({c for c in codes if codes.count(c) > 1}):
        issues.append(f"hreflang {code} is declared {codes.count(code)} times")
    if page_url and re.match(r"^https?://", page_url, re.I):
        absolute = [h for _, h in alts if re.match(r"^https?://", h, re.I)]
        if absolute and not any(_same_page(h, page_url) for h in absolute):
            issues.append("no self-referencing hreflang (the page must list itself among its alternates)")
    if "x-default" not in codes:
        issues.append("no x-default alternate")
    return alts, issues


def canonical_relation(parser, page_url):
    """('self' | 'other' | 'missing' | 'conflict', absolute canonical or None)."""
    hrefs = [h.strip() for h in parser.link_hrefs("canonical") if h.strip()]
    if not hrefs:
        return "missing", None
    absolute = [urllib.parse.urljoin(page_url, h) for h in hrefs]
    if len(set(absolute)) > 1:
        return "conflict", absolute[0]
    return ("self" if _same_page(absolute[0], page_url) else "other"), absolute[0]


def link_stats(parser, page_url):
    """Counts of internal / external / nofollow / uncrawlable <a> elements."""
    host = (urllib.parse.urlsplit(page_url).netloc or "").lower().removeprefix("www.")
    stats = {"internal": 0, "external": 0, "nofollow": 0, "uncrawlable": 0, "empty_text": 0}
    for a in parser.anchors:
        href = a["href"].strip()
        low = href.lower()
        if low.startswith(("mailto:", "tel:", "sms:")):
            continue
        if not href or href == "#" or low.startswith("javascript:"):
            stats["uncrawlable"] += 1
            continue
        if href.startswith("#"):
            continue  # in-page jump link
        target = urllib.parse.urlsplit(urllib.parse.urljoin(page_url, href))
        if target.scheme not in ("http", "https"):
            continue
        same = target.netloc.lower().removeprefix("www.") == host
        stats["internal" if same else "external"] += 1
        if "nofollow" in a["rel"].split():
            stats["nofollow"] += 1
        if same and not a["text"]:
            stats["empty_text"] += 1
    return stats


# --------------------------------------------------------------------------
# robots.txt
# --------------------------------------------------------------------------

# Fields no crawler is confused by. Each is honoured by at least one major crawler or
# published by a major CDN, so their presence is not a syntax problem.
EXTENSION_FIELDS = {"crawl-delay", "host", "clean-param", "request-rate", "visit-time",
                    "content-signal", "content-usage"}
_TOKEN_RX = re.compile(r"[A-Za-z0-9_-]+")


class RobotsGroups(list):
    """The parsed groups, plus the AI-usage preference lines found anywhere in the file."""

    def __init__(self):
        super().__init__()
        self.signals = []  # (field, value, lineno) for Content-Signal / Content-Usage


def parse_robots(text):
    """Line-accurate robots.txt parser. Returns groups, sitemaps, problems."""
    groups = RobotsGroups()  # {"agents": [...], "rules": [(kind, path, lineno)], "line": n}
    sitemaps = []            # (url, lineno)
    problems = []            # (lineno, message)
    current = None
    collecting_agents = False

    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if ":" not in line:
            problems.append((lineno, f"unparseable line (no ':'): {raw.strip()[:80]!r}"))
            continue
        field, value = line.split(":", 1)
        field = field.strip().lower()
        value = value.strip()

        if field == "user-agent":
            if current is None or not collecting_agents:
                current = {"agents": [], "rules": [], "line": lineno, "crawl_delay": None}
                groups.append(current)
                collecting_agents = True
            current["agents"].append(value)
            continue
        if field in ("allow", "disallow"):
            # Only a rule ends a run of User-agent lines (RFC 9309 2.1); other fields
            # between them do not split the group.
            collecting_agents = False
            if current is None:
                problems.append((lineno, f"{field.title()} before any User-agent line -- rule is ignored"))
                continue
            current["rules"].append((field, value, lineno))
            continue
        if field == "sitemap":
            sitemaps.append((value, lineno))
            continue
        if field in ("content-signal", "content-usage"):
            groups.signals.append((field, value, lineno))
            continue
        if field == "crawl-delay":
            if current is not None:
                current["crawl_delay"] = value
            continue
        if field == "noindex":
            problems.append((lineno, "Noindex is not a robots.txt rule (Google dropped it in 2019) -- "
                                     "use a robots meta tag or X-Robots-Tag"))
            continue
        if field not in EXTENSION_FIELDS:
            problems.append((lineno, f"unknown directive {field!r} -- crawlers ignore it"))

    return groups, sitemaps, problems


def _agent_token(value):
    """The product token of a User-agent line, lower-cased ('*' for the wildcard)."""
    value = value.strip()
    if value.startswith("*"):
        return "*"
    m = _TOKEN_RX.match(value)
    return m.group(0).lower() if m else ""


def _match_len(pattern, path):
    """robots.txt path matching with * and $. Returns the rule's specificity or -1."""
    if pattern == "":
        return -1
    regex = ""
    for ch in pattern:
        if ch == "*":
            regex += ".*"
        elif ch == "$":
            regex += "$"
        else:
            regex += re.escape(ch)
    if re.match(regex, path):
        return len(pattern)
    return -1


def matching_groups(groups, agent):
    """RFC 9309 2.2.1: every group that names the crawler's product token applies, and
    their rules are combined; only when no group names it do the `*` groups apply."""
    token = agent.lower()
    named = [g for g in groups if any(_agent_token(a) == token for a in g["agents"])]
    return named or [g for g in groups if any(_agent_token(a) == "*" for a in g["agents"])]


def robots_verdict(groups, agent, path="/"):
    """Most specific group wins, groups for one token are merged, longest rule wins,
    Allow wins a tie. Returns (verdict, deciding rule, line number)."""
    chosen = matching_groups(groups, agent)
    if not chosen:
        return ("allowed", "no matching group", None)

    best = None  # (length, kind, lineno, value)
    for group in chosen:
        for kind, value, lineno in group["rules"]:
            if kind == "disallow" and value == "":
                continue  # "Disallow:" with empty value means allow all
            n = _match_len(value, path)
            if n >= 0 and (best is None or n > best[0] or (n == best[0] and kind == "allow")):
                best = (n, kind, lineno, value)
    if best is None:
        return ("allowed", f"group at line {chosen[0]['line']} has no matching rule", chosen[0]["line"])
    kind, lineno, value = best[1], best[2], best[3]
    return ("allowed" if kind == "allow" else "blocked", f"{kind.title()}: {value}", lineno)


def _sample_path(pattern):
    path = pattern.replace("*", "x").rstrip("$")
    return path if path.startswith("/") else "/" + path


def shadowed_rules(groups, agents=None):
    """Paths the `*` group disallows that a named crawler may still fetch.

    A crawler with its own group obeys only that group -- the `*` rules are not
    inherited. `User-agent: Googlebot / Allow: /` therefore opens every path the
    `*` group meant to keep private. Returns [(agent, [paths])]. `agents` limits the
    report to those tokens (case-insensitive)."""
    wanted = {a.lower() for a in agents} if agents else None
    star_rules = [v for g in groups if any(_agent_token(a) == "*" for a in g["agents"])
                  for k, v, _ in g["rules"] if k == "disallow" and v not in ("", "/")]
    if not star_rules:
        return []
    display = {}
    for g in groups:
        for a in g["agents"]:
            token = _agent_token(a)
            if token and token != "*":
                display.setdefault(token, _TOKEN_RX.match(a.strip()).group(0))
    out = []
    for token in sorted(display):
        if wanted is not None and token not in wanted:
            continue
        if robots_verdict(groups, token, "/")[0] == "blocked":
            continue  # shut out entirely: nothing is exposed
        exposed = []
        for rule in dict.fromkeys(star_rules):
            sample = _sample_path(rule)
            if robots_verdict(groups, "seo-probe-unnamed-crawler", sample)[0] == "blocked" \
                    and robots_verdict(groups, token, sample)[0] == "allowed":
                exposed.append(rule)
        if exposed:
            out.append((display[token], exposed))
    return out


# --------------------------------------------------------------------------
# Output helpers
# --------------------------------------------------------------------------


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join("" if c is None else str(c).replace("|", "\\|") for c in r) + " |")
    return "\n".join(out)


def flag(cond, good="OK", bad="ISSUE"):
    return good if cond else bad


def truncate(s, n=90):
    s = (s or "").replace("\n", " ")
    return s if len(s) <= n else s[: n - 1] + "…"


def normalise_origin(target):
    if not re.match(r"^https?://", target):
        target = "https://" + target
    p = urllib.parse.urlparse(target)
    return f"{p.scheme}://{p.netloc}"


def die(msg, code):
    print(f"\n**seo-probe: {msg}**", file=sys.stderr)
    sys.exit(code)


# --------------------------------------------------------------------------
# Commands
# --------------------------------------------------------------------------

POLICY_HELP = """
The request never left this machine's network boundary -- the egress proxy refused
the tunnel. This is an environment permission, not a fault in the target site, and
retrying will not help.

Fix (pick one):
  * Claude Code on the web: the session environment's network policy does not allow
    this host. Change the environment's network access setting (or add the host to
    its allowlist) and start a new session.
    Docs: https://code.claude.com/docs/en/claude-code-on-the-web
  * Run the audit from Claude Code CLI on a machine with normal internet access.
  * If the client can share exports (Search Console, Screaming Frog, PageSpeed),
    run the audit in owned-data mode instead -- see owned-data-guide.md.

Do NOT write an audit finding about a page you could not fetch.
""".strip()


def cmd_preflight(args):
    origin = normalise_origin(args.target)
    print(f"## Preflight: {origin}\n")
    res = fetch(origin + "/", ua=args.ua_string, timeout=args.timeout)

    if res.error_kind == "policy":
        print(f"**Result: BLOCKED BY NETWORK POLICY** — {res.error}\n")
        print(POLICY_HELP)
        return 3
    if res.error_kind == "network":
        print(f"**Result: UNREACHABLE** — {res.error}\n")
        print("Check the domain spelling, then confirm the site is up from a browser.")
        return 5
    if res.status in (401, 407):
        print(f"**Result: BLOCKED BY THE SITE** — HTTP {res.status}: the site asks for credentials.\n")
        print("Password-protected (often a staging site). Crawlers get the same answer, so there is\n"
              "nothing public to audit at this address -- confirm the production URL with the client.")
        return 4
    if res.error_kind == "site" or (res.status in (403, 429)):
        print(f"**Result: BLOCKED BY THE SITE** — HTTP {res.status} for UA `{args.ua_string[:60]}`\n")
        print(
            "The origin refused an automated fetcher (bot protection). That is itself a\n"
            "reportable GEO finding: AI crawlers are likely refused the same way.\n"
            "Run `seo-probe.py bots <url>` to see which crawlers are refused, and report the\n"
            "difference rather than working around the protection."
        )
        return 4
    if res.error:
        print(f"**Result: FAILED** — {res.error}\n")
        return 5
    if res.status and res.status >= 500:
        print(f"**Result: ORIGIN ERROR** — HTTP {res.status}\n")
        print("The network path works, but the site is failing right now. An audit run now would\n"
              "measure the outage, not the site. Retry later; if it persists, the outage is the finding.")
        return 5

    print(f"**Result: OK** — HTTP {res.status}, {len(res.body):,} bytes, "
          f"TTFB {round(res.ttfb * 1000)}ms\n")
    if res.status != 200:
        print(f"**WARNING** — the homepage answers HTTP {res.status}, not 200. Fetching works, but "
              "check this is the right address before auditing it.\n")
    if res.chain[:-1]:
        print("Redirect chain:")
        for h in res.chain[:-1]:
            print(f"- {h.status} {h.url} → {h.location}")
        print()
    print(f"Final URL: {res.final_url}")
    print("\nFetching works. Proceed with the audit.")
    return 0


def _section_summary(sections):
    if not sections:
        return "no headings"
    return (f"{len(sections)} sections: median {round(statistics.median(sections))}, "
            f"longest {max(sections)}")


def _page_facts(res, parser):
    """Return a list of (label, value, verdict) rows for one page."""
    title = parser.title
    descs = [d for d in parser.meta_all("description") if d.strip()]
    desc = descs[0] if descs else None
    relation, canonical = canonical_relation(parser, res.final_url)
    flags = robots_flags(parser, res.headers)
    snippet, snippet_why = snippet_verdict(flags)
    misplaced = parser.misplaced_head_tags()
    duplicates = parser.duplicate_head_tags()
    sections = parser.section_word_counts()
    h1s = [h for h in parser.headings if h[0] == 1]
    imgs_no_alt = [i for i in parser.images if i["alt"] is None]
    imgs_empty_alt = [i for i in parser.images if i["alt"] == ""]
    blocks, jsonld_errors = parser.jsonld()
    types = sorted({t for b in blocks for t in b[0]})
    ogs = {k for k, _ in parser.metas if k.startswith("og:")}
    tws = {k for k, _ in parser.metas if k.startswith("twitter:")}
    alts, hreflang_problems = hreflang_issues(parser, res.final_url)
    links = link_stats(parser, res.final_url)
    blocking = parser.blocking_scripts()
    first_img = parser.images[0] if parser.images else None
    hops = len(res.chain) - 1

    canon_note = {"self": "self", "other": "points at ANOTHER URL", "conflict": "CONFLICTING canonicals",
                  "missing": ""}[relation]
    rows = [
        ("HTTP status", res.status, flag(res.status == 200)),
        ("TTFB (document hop, one sample)", f"{round(res.ttfb * 1000)}ms", flag(res.ttfb < 0.8, "OK", "SLOW")),
        ("HTML bytes", f"{len(res.body):,}" + (" (TRUNCATED at the read limit)" if res.truncated else ""), ""),
        ("Redirect hops", hops, flag(hops <= 1)),
        ("title", f"{truncate(title)!r} ({len(title)} chars)" if title else "MISSING",
         "ISSUE" if not title else flag(15 <= len(title) <= 65, "OK", "REVIEW")),
        ("meta description", f"{truncate(desc)!r} ({len(desc)} chars)" if desc else "MISSING",
         "ISSUE" if not desc else flag(70 <= len(desc) <= 165, "OK", "REVIEW")),
        ("canonical", f"{canonical} ({canon_note})" if canonical else "MISSING",
         "ISSUE" if relation in ("missing", "conflict") else flag(relation == "self", "OK", "REVIEW")),
        ("robots (meta + X-Robots-Tag)", " · ".join(flags["raw"]) or "(none)",
         flag(not flags["noindex"], "OK", "NOINDEX")),
        ("Snippet / AI-answer eligibility", snippet_why, snippet),
        ("Head tags outside <head>", ", ".join(misplaced) or "none", flag(not misplaced)),
        ("Duplicate head tags", "; ".join(duplicates) or "none", flag(not duplicates)),
        ("html lang", parser.html_lang or "MISSING", flag(bool(parser.html_lang))),
        ("H1 count", len(h1s), "ISSUE" if not h1s else flag(len(h1s) == 1, "OK", "REVIEW")),
        ("H1 text", truncate(h1s[0][1]) if h1s else "-", ""),
        ("Headings (h2/h3)",
         f"{sum(1 for h in parser.headings if h[0] == 2)}/{sum(1 for h in parser.headings if h[0] == 3)}", ""),
        ("Body word count", parser.body_words, flag(parser.body_words >= 250, "OK", "THIN")),
        ("Section lengths (words)", _section_summary(sections), ""),
        ("JSON-LD blocks", len(blocks) + len(jsonld_errors), flag(bool(blocks))),
        ("JSON-LD @types", ", ".join(types) or "NONE", flag(bool(types))),
        ("JSON-LD parse errors", len(jsonld_errors), flag(not jsonld_errors)),
        ("og: tags", ", ".join(sorted(ogs)) or "NONE",
         flag({"og:title", "og:description", "og:image"} <= ogs)),
        ("twitter: tags", ", ".join(sorted(tws)) or "NONE", flag(bool(tws))),
        ("hreflang alternates", f"{len(alts)}" + (f" — {'; '.join(hreflang_problems[:3])}" if hreflang_problems else ""),
         "" if not alts else flag(not hreflang_problems)),
        ("Images", f"{len(parser.images)} total, {len(imgs_no_alt)} missing alt, "
                   f"{len(imgs_empty_alt)} empty alt", flag(not imgs_no_alt)),
        ("First image", "-" if not first_img else
         (f"loading=lazy ({truncate(first_img['src'], 50)})" if first_img["loading"] == "lazy" else "not lazy-loaded"),
         "" if not first_img else flag(first_img["loading"] != "lazy", "OK", "REVIEW")),
        ("Links", f"{links['internal']} internal, {links['external']} external, {links['nofollow']} nofollow, "
                  f"{links['uncrawlable']} not crawlable (no href / javascript:)",
         flag(links["uncrawlable"] == 0, "OK", "REVIEW")),
        ("Scripts", f"{parser.script_count} tags, ~{parser.inline_script_bytes:,}B inline, "
                    f"{len(blocking)} render-blocking in <head>", flag(not blocking, "OK", "REVIEW")),
        ("content-encoding", res.headers.get("content-encoding", "NONE"),
         flag(res.headers.get("content-encoding"))),
        ("cache-control", res.headers.get("cache-control", "(none)"), ""),
        ("server / CDN", res.headers.get("server", "?") + " " +
         " ".join(f"{k}={v}" for k, v in res.headers.items()
                  if k in ("cf-cache-status", "x-vercel-cache", "x-cache", "age")), ""),
    ]
    return rows, jsonld_errors, sections


def _render_check(parser, res=None):
    """Is the primary content server-rendered? The single most important GEO check.

    A JavaScript mount point is only evidence of client rendering when it is EMPTY:
    `<div id="app">` wrapped around server-rendered copy is how half the web is built.
    """
    shell = parser.shell_roots
    words = parser.body_words
    inside = parser.shell_inside_words()
    # "Loading…" inside the mount point is still an empty mount; real copy is not.
    empty_mount = bool(shell) and inside is not None and inside < 5
    if empty_mount and words < 60:
        return ("CLIENT-RENDERED (critical)",
                f"body has {words} words and an empty `<div id=\"{shell[0]}\">` mount point — "
                "primary content is injected by JavaScript. Search crawlers render this "
                "with delay; AI crawlers largely do not execute JS at all.")
    if empty_mount and words < 250:
        return ("POSSIBLY CLIENT-RENDERED (review)",
                f"an empty `<div id=\"{shell[0]}\">` mount point with {words} words of static text "
                "around it — check whether the main content is injected by JavaScript.")
    if words < 15:
        return ("NEARLY EMPTY (critical)",
                f"raw HTML carries only {words} words of visible text — verify the content "
                "is not client-injected or behind an auth wall.")
    if words < 250:
        return ("THIN (review)", f"{words} words of server-rendered text.")
    return ("SERVER-RENDERED (ok)", f"{words} words of visible text present in raw HTML.")


def _target_url(target):
    return target if re.match(r"^https?://", target) else "https://" + target


def cmd_page(args):
    url = _target_url(args.target)
    res = fetch(url, ua=args.ua_string, timeout=args.timeout)
    if res.error:
        print(f"## Page: {url}\n\n**FETCH FAILED ({res.error_kind}):** {res.error}\n")
        if res.error_kind == "policy":
            print(POLICY_HELP)
            return 3
        return 4 if res.error_kind == "site" else 5

    parser = parse_html(res.text)
    rows, jsonld_errors, sections = _page_facts(res, parser)
    verdict, why = _render_check(parser, res)
    flags = robots_flags(parser, res.headers)
    relation, canonical = canonical_relation(parser, res.final_url)

    if args.json:
        blocks, _ = parser.jsonld()
        alts, hreflang_problems = hreflang_issues(parser, res.final_url)
        print(json.dumps({
            "response": res.as_dict(),
            "title": parser.title,
            "titles": parser.titles,
            "description": parser.meta("description"),
            "canonical": canonical,
            "canonical_relation": relation,
            "robots": {k: v for k, v in flags.items()},
            "snippet_eligibility": snippet_verdict(flags)[0],
            "head_tags_in_body": parser.misplaced_head_tags(),
            "duplicate_head_tags": parser.duplicate_head_tags(),
            "robots_meta": parser.meta("robots"),
            "lang": parser.html_lang,
            "headings": [[h[0], h[1]] for h in parser.headings],
            "body_words": parser.body_words,
            "section_words": sections,
            "jsonld_types": sorted({t for b in blocks for t in b[0]}),
            "jsonld_errors": jsonld_errors,
            "hreflang": alts,
            "hreflang_issues": hreflang_problems,
            "links": link_stats(parser, res.final_url),
            "images_missing_alt": sum(1 for i in parser.images if i["alt"] is None),
            "render_blocking_scripts": parser.blocking_scripts(),
            "rendering": verdict,
        }, indent=2))
        return 0

    print(f"## Page: {res.final_url}")
    print(f"_probed {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())} as `{args.ua}`_\n")
    if len(res.chain) > 1:
        print("**Redirect chain:** " + " → ".join(f"{h.status} ({round(h.elapsed * 1000)}ms)" for h in res.chain[:-1]) +
              f" → {res.status} {res.final_url}\n")
    print(f"**Rendering: {verdict}** — {why}\n")
    print(md_table(["Signal", "Observed value", "Verdict"], rows))
    if parser.misplaced_head_tags():
        print("\n**Head tags outside `<head>`:** " + ", ".join(parser.misplaced_head_tags()) +
              f" arrive in the body of the HTML served to the `{args.ua}` user agent. Google reads "
              "`rel=canonical` only from the head, and a crawler that does not run JavaScript never sees a "
              "framework move the tags. A server may answer crawlers differently: run `bots` on this URL "
              "before reporting it -- the finding is the crawlers that still get the tags in the body. In "
              "Next.js this is streaming metadata on a dynamically rendered route — "
              "`fix-playbook.md#meta-in-head`.")
    if jsonld_errors:
        print("\n**JSON-LD errors:**")
        for idx, msg in jsonld_errors:
            print(f"- block #{idx}: {msg}")
    if parser.headings:
        print("\n**Heading outline:**")
        for level, text, _ in parser.headings[:25]:
            print(f"{'  ' * (level - 1)}- H{level}: {truncate(text, 70)}")
        if len(parser.headings) > 25:
            print(f"  … {len(parser.headings) - 25} more")
    if args.out:
        os.makedirs(args.out, exist_ok=True)
        name = re.sub(r"[^a-zA-Z0-9]+", "_", urllib.parse.urlparse(res.final_url).path or "index")[:60]
        path = os.path.join(args.out, f"{name or 'index'}.html")
        with open(path, "wb") as fh:
            fh.write(res.body)
        print(f"\n_raw HTML saved to {path}_")
    return 0


def bot_matrix(url, timeout=20, names=None):
    """Fetch one URL as each crawler. Returns (rows, policy_error)."""
    rows = []
    for name in names or BOT_MATRIX:
        r = fetch(url, ua=UA_PRESETS[name], timeout=timeout)
        if r.error_kind == "policy":
            return rows, r.error
        row = {"ua": name, "status": r.status, "error": r.error, "kind": r.error_kind, "bytes": len(r.body),
               "words": None, "title": None, "misplaced": [], "noindex": None, "final": r.final_url}
        if r.status and not r.error:
            p = parse_html(r.text)
            row.update(words=p.body_words, title=p.title, misplaced=p.misplaced_head_tags(),
                       noindex=robots_flags(p, r.headers)["noindex"])
        rows.append(row)
    return rows, None


def bot_findings(rows):
    """Differences between what a browser gets and what each crawler gets."""
    base = next((r for r in rows if r["ua"] == "browser" and r["status"] == 200), None) or \
        next((r for r in rows if r["status"] == 200), None)
    findings = []
    if base is None:
        return ["no user agent received HTTP 200 -- nothing to compare"]
    refused = [r for r in rows if r is not base and (r["status"] in (401, 403, 406, 429, 503) or r["kind"] == "site"
                                                     or (r["error"] and not r["status"]))]
    if refused:
        findings.append("REFUSED at the edge: " + ", ".join(f"{r['ua']} (HTTP {r['status'] or 'no response'})" for r in refused)
                        + f" while `{base['ua']}` gets HTTP 200. robots.txt cannot show this -- it is a CDN/WAF "
                          "bot rule. Vendors verify their crawlers by IP range, so a refusal of this machine's "
                          "request is indicative: confirm in the CDN's bot settings.")
    for r in rows:
        if r is base or r["status"] != 200 or r["words"] is None:
            continue
        if base["words"] and abs(r["words"] - base["words"]) > max(100, base["words"] * 0.5):
            findings.append(f"DIFFERENT CONTENT for {r['ua']}: {r['words']} words vs {base['words']} for "
                            f"`{base['ua']}` -- cloaking, a bot-only variant, or a challenge page.")
        elif (r["title"] or "") != (base["title"] or ""):
            findings.append(f"DIFFERENT TITLE for {r['ua']}: {truncate(r['title'], 50)!r} vs "
                            f"{truncate(base['title'], 50)!r}.")
        if r["noindex"] and not base["noindex"]:
            findings.append(f"NOINDEX only for {r['ua']}.")
    body = [r["ua"] for r in rows if r["misplaced"]]
    head = [r["ua"] for r in rows if r["status"] == 200 and r["words"] is not None and not r["misplaced"]]
    if body:
        findings.append("HEAD TAGS IN <body> for: " + ", ".join(body)
                        + (f" (in <head> for: {', '.join(head)})" if head else "")
                        + ". Streaming metadata: crawlers that do not run JavaScript get title, canonical and "
                          "robots meta outside the head -- fix-playbook.md#meta-in-head.")
    return findings


def cmd_bots(args):
    url = _target_url(args.target)
    print(f"## Crawler matrix: {url}")
    print(f"_fetched {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())} as {len(BOT_MATRIX)} user agents_\n")
    rows, blocked = bot_matrix(url, args.timeout)
    if blocked:
        print(f"**BLOCKED:** {blocked}\n")
        print(POLICY_HELP)
        return 3
    print(md_table(["User agent", "HTTP", "Bytes", "Words", "Title", "Head tags in <body>"],
                   [[r["ua"], r["status"] if r["status"] else f"FAILED: {truncate(r['error'], 40)}", f"{r['bytes']:,}",
                     "-" if r["words"] is None else r["words"], truncate(r["title"] or "-", 40),
                     ", ".join(r["misplaced"]) or "-"] for r in rows]))
    findings = bot_findings(rows)
    print("\n### Verdict\n")
    if findings:
        for f in findings:
            print(f"- {f}")
    else:
        print("- Every user agent received the same status, the same content, and head tags in `<head>`.")
    print("\n_These requests carry crawler user-agent strings from this machine's IP. A site that verifies "
          "crawlers by IP may treat them differently from the real crawler: read a refusal as a lead to "
          "confirm, a pass as real._")
    return 0


def cmd_redirects(args):
    origin = normalise_origin(args.target)
    host = urllib.parse.urlparse(origin).netloc
    apex = host[4:] if host.startswith("www.") else host
    variants = [
        f"http://{apex}/",
        f"http://www.{apex}/",
        f"https://{apex}/",
        f"https://www.{apex}/",
    ]
    print(f"## Canonicalisation matrix: {apex}\n")
    rows, finals = [], []
    blocked = None
    for v in variants:
        r = fetch(v, ua=args.ua_string, timeout=args.timeout, method="GET")
        if r.error:
            rows.append([v, "-", "-", f"FAILED: {r.error}"])
            if r.error_kind == "policy":
                blocked = r.error
            continue
        hops = len(r.chain) - 1
        rows.append([v, r.status, hops, r.final_url])
        finals.append(r.final_url)
    print(md_table(["Requested", "Final status", "Hops", "Final URL"], rows))

    if blocked:
        print(f"\n**BLOCKED:** {blocked}\n")
        print(POLICY_HELP)
        return 3

    distinct = {f.rstrip("/") for f in finals}
    print()
    if len(finals) < 2:
        print(f"**Verdict: INSUFFICIENT DATA** — only {len(finals)} of 4 variants responded. "
              "Report the failures above rather than a canonicalisation verdict.")
    elif len(distinct) == 1:
        print(f"**Verdict: OK** — all {len(finals)} responding variants converge on `{finals[0]}`.")
    else:
        print(f"**Verdict: ISSUE** — variants resolve to {len(distinct)} different URLs: "
              + ", ".join(f"`{d}`" for d in sorted(distinct))
              + ". Split link equity and duplicate indexing risk.")
    if any(f.startswith("http://") for f in finals):
        print("\n**HTTP is served without a redirect to HTTPS** — the insecure variant is a crawlable duplicate.")
    if any(isinstance(r[2], int) and r[2] > 1 for r in rows):
        print("\n**Redirect chains longer than one hop detected** — each extra hop costs "
              "crawl budget and leaks a little link equity.")

    # Soft-404 probe, against whichever origin actually answered.
    live = urllib.parse.urlparse(finals[0]) if finals else urllib.parse.urlparse(origin)
    probe = f"{live.scheme}://{live.netloc}/seo-probe-nonexistent-{int(time.time())}"
    r404 = fetch(probe, ua=args.ua_string, timeout=args.timeout)
    print("\n### Soft-404 check\n")
    if r404.error:
        print(f"- probe failed: {r404.error}")
    else:
        ok = r404.status in (404, 410)
        print(f"- `{probe}` → **HTTP {r404.status}** — "
              + ("correct" if ok else "**SOFT 404**: a missing page returns a success status, "
                                      "so search engines index unlimited junk URLs"))
    return 0


def cmd_robots(args):
    origin = normalise_origin(args.target)
    url = origin + "/robots.txt"
    res = fetch(url, ua=args.ua_string, timeout=args.timeout)
    print(f"## robots.txt: {url}\n")
    if res.error:
        print(f"**FETCH FAILED ({res.error_kind}):** {res.error}\n")
        if res.error_kind == "policy":
            print(POLICY_HELP)
            return 3
        return 5
    if res.status and res.status >= 500:
        print(f"**HTTP {res.status}** — robots.txt is failing. Google treats a 5xx robots.txt as "
              "\"do not crawl anything\" until it recovers: this blocks the whole site, not just the file.")
        return 0
    if res.status != 200 or b"<html" in res.body[:500].lower():
        print(f"**HTTP {res.status}** — no robots.txt served. Crawling is unrestricted by "
              "default, but there is also no sitemap directive and no explicit AI-crawler "
              "policy. Recommend adding one.")
        return 0

    text = res.text
    groups, sitemaps, problems = parse_robots(text)
    print(f"Served {len(res.body):,} bytes, {len(text.splitlines())} lines, "
          f"{len(groups)} user-agent group(s).\n")

    rows = []
    for name, kind in CRAWLERS:
        verdict, why, lineno = robots_verdict(groups, name)
        rows.append([name, kind, verdict.upper(), why, lineno or "-"])
    print(md_table(["Crawler", "Class", "Homepage access", "Deciding rule", "Line"], rows))
    notes = [f"- `{name}` — {CRAWLER_NOTES[name]}" for name, _ in CRAWLERS if name in CRAWLER_NOTES]
    print("\n" + "\n".join(notes))

    print("\n### Sitemap directives\n")
    if sitemaps:
        for u, ln in sitemaps:
            print(f"- line {ln}: `{u}`" + ("" if re.match(r"^https?://", u, re.I) else " — **not an absolute URL**"))
    else:
        print("- **MISSING** — no `Sitemap:` directive in robots.txt.")

    shadows = shadowed_rules(groups)
    if shadows:
        print("\n### Rules that named groups do NOT inherit\n")
        print("A crawler with its own group obeys only that group; the `*` rules do not apply to it.\n")
        for agent, paths in shadows:
            print(f"- `{agent}` may fetch {len(paths)} path(s) that `*` disallows: "
                  + ", ".join(f"`{p}`" for p in paths[:6]) + (" …" if len(paths) > 6 else ""))

    if groups.signals:
        print("\n### AI-usage preference signals\n")
        for field, value, ln in groups.signals:
            print(f"- line {ln}: `{field}: {value}`")
        print("\nThese state preferences (search / ai-input / ai-train); they do not block crawling. "
              "`ai-train=no` is a licensing choice; `search=no` or `ai-input=no` asks AI search not to "
              "use the content, which works against being cited.")

    if problems:
        print("\n### Syntax problems\n")
        for ln, msg in problems:
            print(f"- line {ln}: {msg}")

    blocked_cite = [r[0] for r in rows if r[2] == "BLOCKED" and r[1] in ("ai-search", "ai-user")]
    blocked_train = [r[0] for r in rows if r[2] == "BLOCKED" and r[1] == "ai-training"]
    blocked_search = [r[0] for r in rows if r[2] == "BLOCKED" and r[1] == "search"]
    print("\n### Verdict\n")
    if blocked_search:
        print(f"- **CRITICAL** — search crawlers blocked at `/`: {', '.join(blocked_search)}")
    if blocked_cite:
        print(f"- AI search / user fetchers blocked at `/`: {', '.join(blocked_cite)} — intentional or not, "
              "this removes the site from those assistants' cited answers.")
    if blocked_train:
        print(f"- Training crawlers blocked at `/`: {', '.join(blocked_train)} — a licensing choice; it does "
              "not affect search or citations.")
    if not (blocked_cite or blocked_search or blocked_train):
        print("- No crawler in the checked set is blocked at `/`.")
    print("- robots.txt is only the stated policy. A CDN or WAF can still refuse a crawler: "
          "`seo-probe.py bots <url>` measures that.")
    if args.out:
        os.makedirs(args.out, exist_ok=True)
        with open(os.path.join(args.out, "robots.txt"), "wb") as fh:
            fh.write(res.body)
    return 0


def _parse_sitemap(body):
    """Return (kind, entries) where kind is 'index' or 'urlset'."""
    if body[:2] == b"\x1f\x8b":
        try:
            body = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(body)
        except zlib.error:
            pass
    text = body.decode("utf-8", "replace")
    kind = "index" if "<sitemapindex" in text else "urlset"
    entries = []
    for m in re.finditer(r"<(?:url|sitemap)\b.*?</(?:url|sitemap)>", text, re.S | re.I):
        chunk = m.group(0)
        loc = re.search(r"<loc>\s*(?:<!\[CDATA\[)?\s*(.*?)\s*(?:\]\]>)?\s*</loc>", chunk, re.S | re.I)
        lastmod = re.search(r"<lastmod>\s*(.*?)\s*</lastmod>", chunk, re.S | re.I)
        if loc:
            url = loc.group(1).strip().replace("&amp;", "&")
            entries.append((url, lastmod.group(1).strip() if lastmod else None))
    return kind, entries


MAX_CHILD_SITEMAPS = 10


def collect_sitemap_urls(url, args, depth=0, seen=None, stats=None):
    """Returns (entries, errors). `stats` records how much of a sitemap index was read,
    so a sampled count is never presented as the whole site."""
    seen = seen if seen is not None else set()
    stats = stats if stats is not None else {}
    if url in seen or depth > 2:
        return [], []
    seen.add(url)
    res = fetch(url, ua=args.ua_string, timeout=args.timeout)
    if res.error or res.status != 200:
        return [], [(url, res.error or f"HTTP {res.status}")]
    kind, entries = _parse_sitemap(res.body)
    if kind == "urlset":
        stats["files"] = stats.get("files", 0) + 1
        return entries, []
    stats["children_total"] = stats.get("children_total", 0) + len(entries)
    stats["children_read"] = stats.get("children_read", 0) + min(len(entries), MAX_CHILD_SITEMAPS)
    urls, errors = [], []
    for child, _ in entries[:MAX_CHILD_SITEMAPS]:
        u, e = collect_sitemap_urls(child, args, depth + 1, seen, stats)
        urls.extend(u)
        errors.extend(e)
    return urls, errors


def _path_buckets(entries, own_host):
    """Sitemap URLs on the site's own host, grouped by first path segment."""
    own = own_host.lower().removeprefix("www.")
    buckets = {}
    for u, _ in entries:
        parts = urllib.parse.urlparse(u)
        if parts.netloc.lower().removeprefix("www.") != own:
            continue  # a stray entry on another host is a finding, not a page of this site
        seg = parts.path.strip("/").split("/")
        buckets.setdefault(seg[0] if seg and seg[0] else "(root)", []).append(u)
    return buckets


def cmd_sitemap(args):
    url = args.target if args.target.endswith(".xml") or "/" in urllib.parse.urlparse(
        args.target if re.match(r"^https?://", args.target) else "https://" + args.target).path.strip("/") \
        else normalise_origin(args.target) + "/sitemap.xml"
    if not re.match(r"^https?://", url):
        url = "https://" + url
    print(f"## Sitemap: {url}\n")
    stats = {}
    entries, errors = collect_sitemap_urls(url, args, stats=stats)
    if errors and not entries:
        first = errors[0][1]
        print(f"**FETCH/PARSE FAILED:** {first}\n")
        if "proxy refused" in str(first):
            print(POLICY_HELP)
            return 3
        print("If the sitemap lives elsewhere, check the `Sitemap:` directive in robots.txt.")
        return 5

    lastmods = [lm for _, lm in entries if lm]
    distinct_lastmod = len(set(lastmods))
    sampled = stats.get("children_total", 0) > stats.get("children_read", 0)
    print(f"- URLs found: **{len(entries):,}**" + (" (a LOWER BOUND — see below)" if sampled else ""))
    if sampled:
        print(f"- **Sampled:** the sitemap index lists {stats['children_total']} child sitemaps; "
              f"the first {stats['children_read']} were read. Never report this count as the size of the site.")
    print(f"- With `<lastmod>`: {len(lastmods):,} ({distinct_lastmod} distinct values)")
    if lastmods:
        print(f"- lastmod range: {min(lastmods)} → {max(lastmods)}")
        if distinct_lastmod == 1 and len(entries) >= 3:
            print("- **ISSUE** — every URL shares one lastmod: the dates are generated, not real. "
                  "Crawlers learn to ignore lastmod when it is not trustworthy.")
    else:
        print("- No `<lastmod>` anywhere. Acceptable — an omitted date is better than a fake one — "
              "but real change dates help crawlers prioritise recrawls.")
    hosts = sorted({urllib.parse.urlsplit(u).netloc.lower() for u, _ in entries})
    own = urllib.parse.urlsplit(url).netloc.lower()
    foreign = [h for h in hosts if h.removeprefix("www.") != own.removeprefix("www.")]
    if foreign:
        print(f"- **ISSUE** — URLs on other hosts than the sitemap's own ({own}): {', '.join(foreign[:4])}")
    if url.startswith("https://") and any(u.startswith("http://") for u, _ in entries):
        print("- **ISSUE** — `http://` URLs listed in an https sitemap: they redirect, so they are not canonical.")
    dupes = len(entries) - len({u for u, _ in entries})
    if dupes:
        print(f"- **ISSUE** — {dupes} duplicate `<loc>` entries.")
    if errors:
        print("\n**Child sitemaps that failed:**")
        for u, e in errors:
            print(f"- `{u}` — {e}")

    # Group by path shape so the sample is representative rather than the first N.
    buckets = _path_buckets(entries, own)
    print("\n### URL groups\n")
    print(md_table(["First path segment", "Count", "Example"],
                   [[k, len(v), truncate(v[0], 70)] for k, v in
                    sorted(buckets.items(), key=lambda kv: -len(kv[1]))[:15]]))

    sample = []
    for k, v in sorted(buckets.items(), key=lambda kv: -len(kv[1])):
        sample.append(v[0])
        if len(sample) >= args.pages:
            break
    print("\n### Recommended sample for page-level audit\n")
    for u in sample:
        print(f"- {u}")
    if args.out:
        os.makedirs(args.out, exist_ok=True)
        path = os.path.join(args.out, "sitemap-urls.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.writelines(f"{u}\t{lm or ''}\n" for u, lm in entries)
        print(f"\n_{len(entries):,} sitemap URL(s) saved to {path} (URL, tab, lastmod)_")
    return 0


def cmd_site(args):
    origin = normalise_origin(args.target)
    print(f"# SEO evidence pack: {origin}")
    print(f"_collected {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())} by "
          f"seo-probe {VERSION} as `{args.ua}`_\n")
    print("> Every value below was measured, not inferred. Cite these values directly;\n"
          "> anything not listed here was not verified.\n")

    rc = cmd_preflight(args)
    if rc != 0:
        return rc
    saved_target = args.target
    print("\n---\n")
    cmd_redirects(args)
    print("\n---\n")
    cmd_robots(args)
    print("\n---\n")
    args.target = origin + "/"
    cmd_bots(args)
    args.target = saved_target
    print("\n---\n")

    sitemap_url = origin + "/sitemap.xml"
    entries, _ = collect_sitemap_urls(sitemap_url, args)
    if not entries:
        robots_res = fetch(origin + "/robots.txt", ua=args.ua_string, timeout=args.timeout)
        if robots_res.ok and robots_res.status == 200:
            _, sitemaps, _ = parse_robots(robots_res.text)
            if sitemaps:
                sitemap_url = sitemaps[0][0]
                entries, _ = collect_sitemap_urls(sitemap_url, args)
    args.target = sitemap_url
    cmd_sitemap(args)
    args.target = saved_target
    print("\n---\n")

    # llms.txt -- reported, never a finding on its own
    llms = fetch(origin + "/llms.txt", ua=args.ua_string, timeout=args.timeout)
    print("## llms.txt (optional)\n")
    if llms.ok and llms.status == 200 and b"<html" not in llms.body[:500].lower():
        print(f"- Present: {len(llms.body):,} bytes, {len(llms.text.splitlines())} lines")
        print(f"- First lines:\n```\n{chr(10).join(llms.text.splitlines()[:8])}\n```")
    else:
        print(f"- Not published (HTTP {llms.status}). Optional: Google's AI features do not use it and "
              "no study has measured an effect on AI citations — see geo-optimization.md. Not a finding.")
    print("\n---\n")

    pages = []
    if entries:
        buckets = _path_buckets(entries, urllib.parse.urlsplit(origin).netloc)
        for _, v in sorted(buckets.items(), key=lambda kv: -len(kv[1])):
            pages.append(v[0])
            if len(pages) >= args.pages:
                break
    if origin + "/" not in pages:
        pages.insert(0, origin + "/")
    pages = pages[: args.pages + 1]

    print(f"# Page-level probes ({len(pages)} pages)\n")
    for u in pages:
        args.target = u
        cmd_page(args)
        print("\n---\n")
    args.target = saved_target
    return 0


# --------------------------------------------------------------------------


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="seo-probe",
        description="Deterministic SEO/GEO evidence collector (stdlib only).",
    )
    ap.add_argument("command",
                    choices=["preflight", "page", "bots", "redirects", "robots", "sitemap", "site"])
    ap.add_argument("target", help="URL, origin, or domain")
    ap.add_argument("--json", action="store_true", help="machine-readable output (page)")
    ap.add_argument("--ua", default="default",
                    help="default | browser | googlebot | bingbot | gptbot | oai-searchbot | claudebot | "
                         "perplexity | <raw UA>")
    ap.add_argument("--timeout", type=float, default=20.0)
    ap.add_argument("--out", help="directory to save fetched bodies into (page, robots, sitemap)")
    ap.add_argument("-n", "--pages", type=int, default=5,
                    help="sitemap URLs to sample (default 5, max 25)")
    args = ap.parse_args(argv)
    args.pages = max(1, min(25, args.pages))
    args.ua_string = UA_PRESETS.get(args.ua, args.ua)

    handlers = {
        "preflight": cmd_preflight,
        "page": cmd_page,
        "bots": cmd_bots,
        "redirects": cmd_redirects,
        "robots": cmd_robots,
        "sitemap": cmd_sitemap,
        "site": cmd_site,
    }
    try:
        return handlers[args.command](args)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
