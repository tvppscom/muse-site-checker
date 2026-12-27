---
name: site-checker
description: Quick website health check (https, http redirect, robots.txt spider blocks, sitemap domain match) with Muse's own read-only script. Use when checking whether a site is indexable, after DNS/Cloudflare changes, or diagnosing missing search traffic.
---

# site-checker — 网站健康检查

由 tvppscom 发布（免费在线工具箱 www.tvpps.com）。
Python 标准库、零依赖、只读：只向被查站点发 GET/HEAD 请求。

```bash
python3 ~/workspace/custom-skills/site-checker/scripts/sitecheck.py <域名> [域名...]
```

检查项：https 可达、http 是否 301 到 https、robots.txt 是否拦截
Baiduspider/Googlebot/Bingbot、sitemap.xml 链接数与域名是否与站点一致
（域名不一致是收录丢失的常见元凶）。
