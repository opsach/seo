#!/usr/bin/env python3
"""A tiny site whose answers depend on the path and on the user agent.

test-scan.py starts it through `seo-scan.py --serve` to pin the URL-mode checks a
directory of files cannot express:

  /blog/hello      head tags in <body> for browsers, in <head> for Bingbot and every AI
                   crawler (a Next.js site with htmlLimitedBots set) -> not a finding
  /blog/partial    in <head> for Bingbot and GPTBot only (a hand-written list that
                   forgot the other AI crawlers)                     -> meta-in-head
  /blog/streamed   head tags in <body> for every user agent          -> meta-in-head
  /blog/<other>    HTTP 200 + noindex for a post that does not exist -> not-found (warn)
  /old-page        301 to /new-page, and listed in the sitemap       -> sitemap-urls
  /dead-link       404, linked from the homepage                     -> links-internal
  /guarded         403 for AI crawler user agents, 200 for a browser -> probe `bots`

Usage: server.py PORT
"""
import re
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

AI = re.compile(r"GPTBot|OAI-SearchBot|ClaudeBot|PerplexityBot", re.I)
HTML_LIMITED = re.compile(r"bingbot|GPTBot|OAI-SearchBot|ClaudeBot|PerplexityBot", re.I)
PARTIAL_LIST = re.compile(r"bingbot|GPTBot", re.I)
SITE = "https://yourbrand.com"
COMMON = ('<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
          '<link rel="icon" href="/favicon.ico"><meta property="og:type" content="website">'
          f'<meta property="og:image" content="{SITE}/og.png"><meta name="twitter:card" content="summary_large_image">')


def page(path, title, desc, body, late=False, extra=""):
    tags = (f'<title>{title}</title><meta name="description" content="{desc}">'
            f'<link rel="canonical" href="{SITE}{path}"><meta property="og:title" content="{title}">'
            f'<meta property="og:description" content="{desc}">{extra}')
    head, tail = (COMMON, tags) if late else (COMMON + tags, "")
    return f'<!DOCTYPE html><html lang="en"><head>{head}</head><body>{body}{tail}</body></html>'


HOME_LD = ('<script type="application/ld+json">{"@context":"https://schema.org","@graph":['
           '{"@type":"Organization","name":"YourBrand","url":"https://yourbrand.com/"},'
           '{"@type":"WebSite","name":"YourBrand","url":"https://yourbrand.com/"}]}</script>')
POST_LD = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"BlogPosting",'
           '"headline":"%s","datePublished":"2026-10-02","author":{"@type":"Person","name":"Sam Ortiz"}}</script>')
TEXT = ("<p>YourBrand keeps a freelancer's books in one place: invoices, receipts and a tax estimate that "
        "updates as each payment is recorded, so the amount owed is never a surprise.</p>")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, status, body, ctype="text/html; charset=utf-8", headers=()):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        ua = self.headers.get("User-Agent", "")
        path = self.path.split("?")[0]
        if path == "/":
            return self.send(200, page("/", "YourBrand -- Bookkeeping Software for Freelancers",
                                       "YourBrand is bookkeeping software for freelancers: invoices, expenses and a "
                                       "tax estimate that updates with every payment.",
                                       "<h1>Bookkeeping software for freelancers</h1>" + TEXT +
                                       '<p><a href="/blog/hello">Hello</a> <a href="/blog/streamed">Streamed</a> '
                                       '<a href="/blog/partial">Partial</a> '
                                       '<a href="/old-page">Old</a> <a href="/dead-link">Dead</a> '
                                       '<a href="/guarded">Guarded</a></p>', extra=HOME_LD))
        if path == "/blog/hello":
            return self.send(200, page(path, "How Invoices Are Numbered in YourBrand",
                                       "Invoice numbers in YourBrand run in one unbroken sequence per tax year, which is "
                                       "what most tax offices ask for.",
                                       "<h1>How invoices are numbered</h1>" + TEXT + '<a href="/">Home</a>',
                                       late=not HTML_LIMITED.search(ua), extra=POST_LD % "How invoices are numbered"))
        if path == "/blog/partial":
            return self.send(200, page(path, "How Expense Categories Map to Tax Lines in YourBrand",
                                       "Each expense category in YourBrand maps to one line of the tax return, so the "
                                       "year-end totals need no re-sorting.",
                                       "<h1>How expense categories map to tax lines</h1>" + TEXT + '<a href="/">Home</a>',
                                       late=not PARTIAL_LIST.search(ua),
                                       extra=POST_LD % "How expense categories map to tax lines"))
        if path == "/blog/streamed":
            return self.send(200, page(path, "How Quarterly Tax Estimates Work in YourBrand",
                                       "A quarterly estimate is a payment toward the year's tax bill, sized from what the "
                                       "quarter earned: how the number is worked out.",
                                       "<h1>How quarterly tax estimates work</h1>" + TEXT + '<a href="/">Home</a>',
                                       late=True, extra=POST_LD % "How quarterly tax estimates work"))
        if path.startswith("/blog/"):
            return self.send(200, '<!DOCTYPE html><html lang="en"><head><meta name="robots" content="noindex">'
                                  "<title>Not found</title></head><body><h1>404</h1>"
                                  "<p>This page could not be found.</p></body></html>")
        if path == "/old-page":
            return self.send(301, "", headers=[("Location", "/new-page")])
        if path == "/new-page":
            return self.send(200, page(path, "Receipt Scanning in YourBrand: How It Works",
                                       "Photograph a receipt and YourBrand reads the supplier, date and total, then files "
                                       "the expense against the right tax category.",
                                       "<h1>Receipt scanning</h1>" + TEXT + '<a href="/">Home</a>'))
        if path == "/guarded":
            if AI.search(ua):
                return self.send(403, "<html><body>Forbidden</body></html>")
            return self.send(200, page(path, "Plans and Pricing for YourBrand Bookkeeping",
                                       "What YourBrand costs: a free plan for the first ten invoices a month and paid "
                                       "plans for freelancers and small studios.",
                                       "<h1>Pricing</h1>" + TEXT + '<a href="/">Home</a>'))
        if path == "/robots.txt":
            return self.send(200, f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", "text/plain")
        if path == "/sitemap.xml":
            urls = "".join(f"<url><loc>{SITE}{p}</loc></url>" for p in ("/", "/blog/hello", "/old-page", "/new-page"))
            return self.send(200, '<?xml version="1.0" encoding="UTF-8"?><urlset '
                                  f'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
                             "application/xml")
        if path == "/favicon.ico":
            return self.send(200, "icon", "image/x-icon")
        if path == "/og.png":      # the share image the pages name: it has to load
            return self.send(200, "\x89PNG\r\n\x1a\n", "image/png")
        return self.send(404, "<!DOCTYPE html><html><head><title>Not found</title></head>"
                              "<body><h1>Not found</h1></body></html>")


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
