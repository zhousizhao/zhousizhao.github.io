# 留言板后端（Cloudflare Workers + D1）

永久免费、**永不休眠**、无需登录即可留言，支持基础蜜罐防刷与 30 秒 IP 频控。

## 3 分钟网页端部署步骤（无需安装任何本地 CLI）

1. **创建 D1 数据库**
   - 登录 [Cloudflare Dashboard](https://dash.cloudflare.com/) → 左侧 **存储和数据库 (Storage & Databases)** → **D1 SQL 数据库** → **创建数据库**，名称填 `zsz-blog-guestbook`。
   - 进入刚建好的数据库 → **控制台 (Console)** → 粘贴 `schema.sql` 里的建表 SQL 并点击 **执行 (Execute)**。

2. **创建并部署 Worker**
   - 左侧 **Workers 和 Pages** → **创建 (Create)** → **从 Hello World 开始**，名称填 `zsz-blog-guestbook` → 点击部署。
   - 点击 **编辑代码 (Edit code)**，把本目录 `worker.js` 的全部内容粘贴覆盖进去 → 点击 **部署 (Deploy)**。
   - 返回 Worker 设置页 → **绑定 (Bindings)** → **添加 (Add)** → 选择 **D1 数据库**：
     - 变量名称（Variable name）：`DB`
     - D1 数据库：选择 `zsz-blog-guestbook`
     - 保存并部署。

3. **绑定自定义子域名（推荐，国内访问更稳）**
   - 如果 `zsz-blog.top` 已托管在 Cloudflare：在 Worker 的 **设置 → 域和路由 (Domains & Routes)** 中直接添加自定义域 `api.zsz-blog.top` 即可自动生效。
   - 如果 `zsz-blog.top` 仍在阿里云 DNS：直接把 `assets/js/site.js` 中的 `GUESTBOOK_API` 改成 Worker 自带的 `https://zsz-blog-guestbook.<你的子域>.workers.dev/comments`（或将域名 DNS 托管迁至 Cloudflare 后绑定 `api.zsz-blog.top`）。
