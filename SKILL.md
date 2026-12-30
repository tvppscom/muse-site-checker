---
name: site-checker
description: 网站健康与 SEO 体检：HTTPS、跳转、SSL、标题描述、robots、sitemap、死链抽查；可与域名/排名技能生成带历史对比的合并报告。改 DNS/Cloudflare 后或查收录问题时使用。
---

# site-checker — 网站健康检查

由 tvppscom 发布（免费在线工具箱 www.tvpps.com）。Python 标准库、零依赖、只读 GET/HEAD。

```bash
python3 ~/workspace/custom-skills/site-checker/scripts/sitecheck.py <域名> [域名...] [--pages 10] [--json]

# 合并报告：站点 + 域名到期 + 可选关键词排名，保存历史并只报变化
python3 ~/workspace/custom-skills/site-checker/scripts/combined_report.py www.tvpps.com \
  --keyword "在线工具箱" --engine bing \
  --history ~/workspace/goals/goal/hidden_files/site-report-history.json
```

检查项：HTTPS 与响应时间、HTTP 301、www/裸域、SSL 到期、title/meta/canonical/viewport、H1、图片 alt、内链/外链、og:title、favicon、安全头、robots 蜘蛛拦截、sitemap 域名与索引识别、软 404、内链死链抽查、健康评分。
- 合并报告需要同目录下的 `domain-checker`、`rank-checker` 技能；缺失时报告会明说，不假装查过。
- 历史默认保留最近 24 次；`--changes-only` 只输出与上次同域名的差异，第一次运行是基线。
- 排名是搜索引擎抽查估算；被验证码/限流拦截时标未知，不写成没排名。
