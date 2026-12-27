#!/usr/bin/env python3
"""site-checker: quick health check for a website. Standard library only.
By tvppscom - free online toolbox: www.tvpps.com
Checks: https reachability, http->https redirect, robots.txt (incl.
Baiduspider/Googlebot blocks), sitemap.xml presence and domain match.
Read-only: only GET/HEAD requests to the site you name."""
import re, sys, urllib.request, urllib.error
UA = "site-checker/1.0 (personal read-only tool)"

def fetch(url, method="GET"):
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, r.geturl(), r.read(200000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except Exception as e:
        return None, url, str(e)

def check(domain):
    domain = re.sub(r"^https?://", "", domain).strip("/")
    print(f"== {domain} ==")
    st, final, _ = fetch(f"https://{domain}/")
    print(f"https: {st} -> {final}")
    # http redirect (no follow)
    class NoRedir(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    opener = urllib.request.build_opener(NoRedir)
    try:
        r = opener.open(urllib.request.Request(f"http://{domain}/", headers={"User-Agent": UA}), timeout=15)
        print(f"http: {r.status} (no redirect)")
    except urllib.error.HTTPError as e:
        print(f"http: {e.code} -> {e.headers.get('Location','')}")
    except Exception as e:
        print(f"http: error {e}")
    st, _, robots = fetch(f"https://{domain}/robots.txt")
    if st == 200:
        blocked = [b for b in ("Baiduspider", "Googlebot", "Bingbot")
                   if re.search(rf"(?is)user-agent:\s*{b}.*?disallow:\s*/\s*(\n|$)", robots)]
        print(f"robots.txt: ok" + (f", BLOCKS {', '.join(blocked)}" if blocked else ", no major spider blocked"))
        sm = re.findall(r"(?im)^sitemap:\s*(\S+)", robots)
        print("robots sitemap lines:", sm or "none")
    else:
        print(f"robots.txt: {st}")
    st, _, smap = fetch(f"https://{domain}/sitemap.xml")
    if st == 200:
        locs = re.findall(r"<loc>([^<]+)</loc>", smap)
        hosts = sorted(set(re.sub(r"^https?://([^/]+).*", r"\1", u) for u in locs))
        print(f"sitemap.xml: {len(locs)} urls, hosts={hosts}" +
              ("  <-- MISMATCH" if hosts and domain not in hosts else ""))
    else:
        print(f"sitemap.xml: {st}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    for d in sys.argv[1:]:
        check(d)
