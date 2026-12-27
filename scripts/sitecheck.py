#!/usr/bin/env python3
"""site-checker v2: deep website health check. Standard library only.
By tvppscom - free online toolbox: www.tvpps.com
Checks: https + response time, http->https redirect, www/non-www,
SSL certificate expiry, title/meta description/canonical/viewport,
security headers, compression, robots.txt spider blocks, sitemap
presence/count/domain match, custom 404. Read-only GET/HEAD only.
Usage: sitecheck.py <domain> [domain...] [--json]"""
import json, re, socket, ssl, sys, time
import urllib.request, urllib.error
from datetime import datetime, timezone

UA = "site-checker/2.1 (personal read-only tool)"

def fetch(url, follow=True, limit=300000):
    class NoRedir(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    opener = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedir)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
    t0 = time.time()
    try:
        with opener.open(req, timeout=15) as r:
            body = r.read(limit)
            if r.headers.get("Content-Encoding") == "gzip":
                import gzip as gz; body = gz.decompress(body)
            return {"status": r.status, "final": r.geturl(), "headers": dict(r.headers),
                    "body": body.decode("utf-8", "replace"), "ms": int((time.time()-t0)*1000)}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "final": url, "headers": dict(e.headers), "body": "",
                "ms": int((time.time()-t0)*1000)}
    except Exception as e:
        return {"status": None, "final": url, "headers": {}, "body": "", "error": str(e),
                "ms": int((time.time()-t0)*1000)}

def ssl_expiry(domain):
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=10) as s:
            with ctx.wrap_socket(s, server_hostname=domain) as ss:
                cert = ss.getpeercert()
        exp = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
        return {"expires": exp.strftime("%Y-%m-%d"),
                "days_left": (exp - datetime.now(timezone.utc)).days,
                "issuer": dict(x[0] for x in cert.get("issuer", [])).get("organizationName")}
    except Exception as e:
        return {"error": str(e)}

def check(domain):
    domain = re.sub(r"^https?://", "", domain).strip("/")
    r = {"domain": domain, "warnings": []}
    home = fetch(f"https://{domain}/")
    r["https"] = {"status": home["status"], "final": home["final"], "ms": home["ms"]}
    if home["status"] != 200: r["warnings"].append(f"https status {home['status']}")
    if home["ms"] > 3000: r["warnings"].append(f"slow homepage {home['ms']}ms")
    http = fetch(f"http://{domain}/", follow=False)
    r["http_redirect"] = {"status": http["status"], "to": http["headers"].get("Location")}
    if not (http["status"] in (301, 308) and str(http["headers"].get("Location","")).startswith("https://")):
        r["warnings"].append("http does not 301 to https")
    alt = domain[4:] if domain.startswith("www.") else "www." + domain
    a = fetch(f"https://{alt}/", follow=False)
    r["alt_host"] = {"host": alt, "status": a["status"], "to": a["headers"].get("Location")}
    r["ssl"] = ssl_expiry(domain)
    if r["ssl"].get("days_left", 999) < 21: r["warnings"].append("SSL expires soon")
    body = home["body"]
    def grab(pat):
        m = re.search(pat, body, re.I | re.S); return m.group(1).strip()[:160] if m else None
    r["seo"] = {
        "title": grab(r"<title>(.*?)</title>"),
        "meta_description": grab(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']*)'),
        "canonical": grab(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']*)'),
        "viewport": bool(re.search(r'name=["\']viewport["\']', body, re.I)),
        "lang": grab(r'<html[^>]+lang=["\']([^"\']*)'),
    }
    if not r["seo"]["title"]: r["warnings"].append("no title")
    if not r["seo"]["meta_description"]: r["warnings"].append("no meta description")
    if not r["seo"]["viewport"]: r["warnings"].append("no viewport (mobile)")
    h = {k.lower(): v for k, v in home["headers"].items()}
    r["headers"] = {k: h.get(k) for k in
                    ("strict-transport-security", "x-content-type-options",
                     "x-frame-options", "content-encoding", "cache-control", "server")}
    if not r["headers"]["strict-transport-security"]: r["warnings"].append("no HSTS")
    robots = fetch(f"https://{domain}/robots.txt")
    if robots["status"] == 200:
        blocked = [b for b in ("Baiduspider", "Googlebot", "Bingbot")
                   if re.search(rf"(?is)user-agent:\s*{b}.*?disallow:\s*/\s*(\n|$)", robots["body"])]
        r["robots"] = {"ok": True, "blocks": blocked,
                       "sitemaps": re.findall(r"(?im)^sitemap:\s*(\S+)", robots["body"])}
        if blocked: r["warnings"].append(f"robots blocks {blocked}")
    else:
        r["robots"] = {"ok": False, "status": robots["status"]}
        r["warnings"].append("no robots.txt")
    sm = fetch(f"https://{domain}/sitemap.xml")
    if sm["status"] == 200:
        locs = re.findall(r"<loc>([^<]+)</loc>", sm["body"])
        hosts = sorted(set(re.sub(r"^https?://([^/]+).*", r"\1", u) for u in locs))
        r["sitemap"] = {"urls": len(locs), "hosts": hosts}
        if hosts and domain not in hosts: r["warnings"].append(f"sitemap host mismatch {hosts}")
    else:
        r["sitemap"] = {"status": sm["status"]}; r["warnings"].append("no sitemap.xml")
    nf = fetch(f"https://{domain}/sitecheck-nonexistent-{int(time.time())}")
    r["custom_404_status"] = nf["status"]
    if nf["status"] == 200: r["warnings"].append("soft 404 (missing page returns 200)")
    r["score"] = max(0, 100 - 10 * len(r["warnings"]))
    return r

def show(r):
    print(f"== {r['domain']}  score {r['score']}/100 ==")
    print(f"https {r['https']['status']} {r['https']['ms']}ms -> {r['https']['final']}")
    print(f"http {r['http_redirect']['status']} -> {r['http_redirect']['to']}")
    print(f"alt {r['alt_host']['host']} {r['alt_host']['status']} -> {r['alt_host']['to']}")
    print(f"ssl expires {r['ssl'].get('expires')} ({r['ssl'].get('days_left')}d, {r['ssl'].get('issuer')})"
          if r['ssl'].get('expires') else "ssl: could not read certificate directly (network/proxy limit)")
    print(f"title: {r['seo']['title']}")
    print(f"meta: {r['seo']['meta_description']}")
    print(f"canonical: {r['seo']['canonical']}  viewport:{r['seo']['viewport']} lang:{r['seo']['lang']}")
    print(f"robots: {r['robots']}")
    print(f"sitemap: {r['sitemap']}  404-test: {r['custom_404_status']}")
    for pt in r.get("page_times", []):
        print(f"  page {pt['ms']}ms {pt['status']} {pt['url']}")
    print("warnings:", "; ".join(r["warnings"]) or "none")

if __name__ == "__main__":
    pages = 0
    argv = sys.argv[1:]
    if "--pages" in argv:
        i = argv.index("--pages"); pages = int(argv[i+1]); argv = argv[:i] + argv[i+2:]
    args = [a for a in argv if a != "--json"]
    if not args: print(__doc__); sys.exit(2)
    results = [check(d) for d in args]
    if pages:
        for r in results:
            sm = fetch(f"https://{r['domain']}/sitemap.xml")
            locs = re.findall(r"<loc>([^<]+)</loc>", sm["body"])[:pages]
            r["page_times"] = []
            for u in locs:
                f = fetch(u)
                r["page_times"].append({"url": u, "status": f["status"], "ms": f["ms"]})
            slow = [x for x in r["page_times"] if x["ms"] > 3000]
            if slow: r["warnings"].append(f"{len(slow)} slow pages >3s")
    if "--json" in sys.argv: print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results: show(r); print()
