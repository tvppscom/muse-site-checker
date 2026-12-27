# muse-site-checker — 网站健康检查（Muse 技能）

> 🧰 免费在线工具箱：**[www.tvpps.com](https://www.tvpps.com)** —— 常用在线工具集合，打开即用。

给 Muse（或任何能跑 Python 的 AI Agent）用的极简网站体检工具，
借鉴社区技能概念、自己重写，零依赖、只读、安全：

- **https 可达性**与 http→https 301 跳转
- **robots.txt**：是否误拦 Baiduspider / Googlebot / Bingbot，sitemap 声明行
- **sitemap.xml**：链接数量、链接域名与站点是否一致（不一致会导致搜索引擎收录错域名，是真实踩过的坑）

## 安装（Muse）

```bash
git clone https://github.com/tvppscom/muse-site-checker.git ~/workspace/custom-skills/site-checker
```

## 直接使用

```bash
python3 scripts/sitecheck.py www.example.com blog.example.com
```

## 许可

MIT

---

🧰 更多免费在线工具：**[www.tvpps.com](https://www.tvpps.com)**

## 作者的其它项目

- 🖥️ 便宜 VPS 优惠文章：[blog.tvpps.com](https://blog.tvpps.com)（美国 VPS 分类）
- 💰 RackNerd 便宜 KVM VPS（年付 $21.99 起，续费同价）：[点击购买](https://my.racknerd.com/aff.php?aff=5534&pid=952)
  —— 这是作者的推广（AFF）链接：通过它购买，作者可能获得佣金，你的购买价格不变。不想用推广链接，可自行搜索 RackNerd 官网购买。
