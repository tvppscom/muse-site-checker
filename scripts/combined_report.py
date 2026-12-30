#!/usr/bin/env python3
"""Combined site + domain + rank report with history diff.

By tvppscom - free online toolbox: www.tvpps.com
Loads sibling skills domain-checker and rank-checker when present. If they are
not installed, the report still contains site-checker results and says what is
missing instead of failing.
"""
import argparse, importlib.util, json, os, sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parents[1]

def load_module(name, path):
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def snapshot(domain, keywords, engine):
    site_mod = load_module("sitecheck", HERE/"sitecheck.py")
    domain_mod = load_module("domaincheck", SKILLS/"domain-checker/scripts/domaincheck.py")
    rank_mod = load_module("rankcheck", SKILLS/"rank-checker/scripts/rankcheck.py")
    report = {
        "domain": domain,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "site": site_mod.check(domain) if site_mod else {"error": "site-checker missing"},
        "domain_info": domain_mod.check(domain) if domain_mod else {"error": "domain-checker not installed"},
        "ranks": [],
    }
    if keywords and rank_mod:
        report["ranks"] = [rank_mod.check(domain, kw, engine) for kw in keywords]
    elif keywords:
        report["ranks"] = [{"error": "rank-checker not installed", "keyword": kw} for kw in keywords]
    return report

def key_values(report):
    site = report.get("site") or {}
    dom = report.get("domain_info") or {}
    rdap = dom.get("rdap") or {}
    values = {
        "site_score": site.get("score"),
        "https_status": (site.get("https") or {}).get("status"),
        "ssl_days_left": (site.get("ssl") or {}).get("days_left"),
        "sitemap_urls": (site.get("sitemap") or {}).get("urls"),
        "warnings": sorted(site.get("warnings") or []),
        "domain_days_left": rdap.get("days_left"),
        "domain_expires": (rdap.get("expires") or "")[:10] or None,
    }
    for r in report.get("ranks") or []:
        values[f"rank:{r.get('engine')}:{r.get('keyword')}"] = r.get("rank")
    return values

def diff(old, new):
    if not old:
        return {"baseline": True, "changes": []}
    a, b = key_values(old), key_values(new)
    changes = []
    for key in sorted(set(a) | set(b)):
        if a.get(key) != b.get(key):
            changes.append({"field": key, "before": a.get(key), "after": b.get(key)})
    return {"baseline": False, "changes": changes}

def load_history(path):
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else data.get("reports", [])

def save_history(path, reports, keep=24):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(reports[-keep:], ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    os.replace(tmp, path)

def main(argv=None):
    p = argparse.ArgumentParser(description="Combined site/domain/rank report; saves history and reports changes.")
    p.add_argument("domain")
    p.add_argument("--keyword", action="append", default=[])
    p.add_argument("--engine", choices=["bing", "baidu"], default="bing")
    p.add_argument("--history", default="site-report-history.json")
    p.add_argument("--changes-only", action="store_true")
    p.add_argument("--no-save", action="store_true")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    history_path = Path(args.history).expanduser()
    history = load_history(history_path)
    previous = next((r for r in reversed(history) if r.get("domain") == args.domain), None)
    report = snapshot(args.domain, args.keyword, args.engine)
    report["diff"] = diff(previous, report)
    if not args.no_save:
        history.append(report)
        save_history(history_path, history)
    if args.json:
        print(json.dumps(report["diff"] if args.changes_only else report, ensure_ascii=False, indent=2))
    else:
        site = report["site"]
        print(f"== {args.domain} combined report ==")
        print(f"checked_at: {report['checked_at']}")
        print(f"site score: {site.get('score')}/100; https: {(site.get('https') or {}).get('status')}; warnings: {'; '.join(site.get('warnings') or []) or 'none'}")
        rdap = (report.get("domain_info") or {}).get("rdap") or {}
        print(f"domain expires: {(rdap.get('expires') or 'unknown')[:10]} ({rdap.get('days_left')} days left)")
        for r in report["ranks"]:
            print(f"rank {r.get('keyword')}: {r.get('rank') or 'not found/blocked'} ({r.get('engine')}, estimate)")
        if report["diff"]["baseline"]:
            print("history: first baseline saved")
        elif report["diff"]["changes"]:
            print("changes since last report:")
            for c in report["diff"]["changes"]:
                print(f"- {c['field']}: {c['before']} -> {c['after']}")
        else:
            print("changes since last report: none")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
