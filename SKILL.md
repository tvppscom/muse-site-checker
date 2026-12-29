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

v2 检查项：https+响应时间、http 301、www/裸域、SSL 到期、title/meta/canonical/viewport、安全头、robots 蜘蛛拦截、sitemap 域名一致性、软 404、健康评分；--json 输出。

v3 新增 SEO 体检：标题/描述长度、H1 数量、图片 alt 缺失、内链/外链数量、og:title、favicon、内链死链抽查（前10条）；中文报告结论先行，数字带日期，速度为抽查值。只查公开页面，不登录后台。
