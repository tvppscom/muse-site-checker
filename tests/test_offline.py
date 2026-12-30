#!/usr/bin/env python3
"""Offline self-check: no network, no account, no paid service."""
import importlib.util, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(name, rel):
    spec=importlib.util.spec_from_file_location(name, ROOT/rel)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
def skill_text(): return (ROOT/"SKILL.md").read_text(encoding="utf-8")
def check_frontmatter():
    text=skill_text(); assert text.startswith("---\n"), "missing frontmatter"
    assert f"name: {ROOT.name}" in text.split("---",2)[1], "name mismatch"
    assert "description:" in text.split("---",2)[1], "missing description"

def main():
    check_frontmatter(); m=load("sitecheck","scripts/sitecheck.py")
    body="<meta content='desc' name='description'><meta property='og:title' content='T'><link href='/c' rel='canonical'>"
    assert m.meta_content(body,"name","description")=="desc"
    assert m.link_href(body,"canonical")=="/c"
    assert m.host_matches("https://blog.tvpps.com/x","www.tvpps.com")
    assert not m.host_matches("https://eviltvpps.com/x","tvpps.com")
    assert m.robots_blocks("User-agent: Googlebot\nDisallow: /\n\nUser-agent: *\nAllow: /")==["Googlebot"]
    c=load("combined","scripts/combined_report.py")
    old={"site":{"score":80,"warnings":[]},"domain_info":{"rdap":{"days_left":100}},"ranks":[]}
    new={"site":{"score":70,"warnings":["no H1"]},"domain_info":{"rdap":{"days_left":99}},"ranks":[]}
    fields={x["field"] for x in c.diff(old,new)["changes"]}; assert {"site_score","warnings","domain_days_left"}<=fields
    print("site-checker offline ok")
if __name__=="__main__": main()
