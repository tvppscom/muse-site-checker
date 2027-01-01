# muse-site-checker — 网站健康检查（Muse 技能）

> 🧰 免费在线工具箱：**[www.tvpps.com](https://www.tvpps.com)** —— 常用在线工具集合，打开即用。

给 Muse（或任何能跑 Python 的 AI Agent）用的极简网站体检工具，
借鉴社区技能概念、自己重写，零依赖、只读、安全：

- **https 可达性 + 响应时间**、http→https 301 跳转、www/裸域互跳
- **SSL 证书**到期时间与签发者（直连受限的网络环境下会如实标注读不到）
- **SEO 基础**：title、meta description、canonical、viewport、lang
- **安全头**：HSTS、X-Content-Type-Options、X-Frame-Options、压缩与缓存
- **robots.txt**：是否误拦 Baiduspider / Googlebot / Bingbot，sitemap 声明行
- **sitemap.xml**：链接数量、链接域名与站点是否一致（不一致会导致搜索引擎收录错域名，是真实踩过的坑）
- **软 404 检测**：不存在的页面是否错误返回 200
- **健康评分** 0-100 与问题清单；支持 `--json` 输出
- **v2.1 新增**：`--pages N` 从 sitemap 抽查 N 个页面逐个测速，揪出慢页面
- **v3 新增 SEO 体检**：标题/描述长度、H1 数量、图片 alt 缺失、内链/外链数量、og:title、favicon、内链死链抽查

## 安装（Muse）

```bash
git clone https://github.com/tvppscom/muse-site-checker.git ~/workspace/custom-skills/site-checker
```

## 直接使用

```bash
python3 scripts/sitecheck.py www.example.com blog.example.com [--json]
```

## 许可

MIT

---

🧰 更多免费在线工具：**[www.tvpps.com](https://www.tvpps.com)**

## 作者的其它项目

- 🖥️ 便宜 VPS 优惠文章：[blog.tvpps.com](https://blog.tvpps.com)（美国 VPS 分类）
- 💰 RackNerd 便宜 KVM VPS（年付 $21.99 起，续费同价）：[点击购买](https://my.racknerd.com/aff.php?aff=5534&pid=952)
  —— 这是作者的推广（AFF）链接：通过它购买，作者可能获得佣金，你的购买价格不变。不想用推广链接，可自行搜索 RackNerd 官网购买。

仓库地址：https://github.com/tvppscom/muse-site-checker


---

# 免费网站 SEO 自检清单（一页清单）

不用付费工具，公开页面就能查。以下为三站实测踩过的坑。

## 首页必查
- [ ] 有 H1 大标题（缺 H1 = 没给搜索引擎看的大标题，可能影响收录排名）
- [ ] 标题带关键词且长度适中（只有站名几个字，搜行业词占不到便宜）
- [ ] 有 meta description（没有的话搜索引擎自己截正文凑，可能截得乱）
- [ ] 有 og:title（分享到微信/X 时显示的标题，没有只显示网址）
- [ ] 有 favicon（浏览器标签页小图标，没有显得不专业）

## 全站必查
- [ ] sitemap.xml 存在且域名正确（换域名后旧域名条目要清掉）
- [ ] robots.txt 没误拦搜索引擎蜘蛛
- [ ] 内链死链抽查（坏链接影响收录和体验）
- [ ] 图片 alt 缺失情况
- [ ] https 正常、http 自动跳 https
- [ ] 移动端适配（手机打开不溢出、不错位）

## 顺序建议
1. 先修影响收录的：H1、标题关键词、描述、sitemap、robots
2. 再修好看/保险的：og:title、favicon、HSTS
3. 有流量后别乱改标题，可能动摇现有排名；保持原样最稳

## Muse 邀请码（新用户 48 小时内）

刚注册 Muse 的朋友注意：邀请码要在注册后 48 小时内兑换，入口是 Muse App「设置 > Redeem referral code」，或网页版「Settings > General > Usage > Redeem invite code」。

作者的邀请码：**`5UKIIR`**。披露：这是作者本人的邀请码，按 Muse 邀请页当前条款，兑换成功时双方都有词元奖励；奖励数和剩余名额以邀请页显示为准，填不了说明名额已用完或已过 48 小时。

New to Muse? Redeem an invite code within 48 hours of joining (App: Settings > Redeem referral code). My code: **`5UKIIR`** — disclosure: this is my own code, and under Muse's current invite terms both sides get bonus tokens when redemption succeeds.

## 2026-12-31 更新

- 新增 combined_report.py 合并站点/域名/排名报告与历史差异；修复编码、meta属性顺序、robots分组和相似域名误判。
- 新增离线自检：`python3 tests/test_offline.py`（不联网）。
