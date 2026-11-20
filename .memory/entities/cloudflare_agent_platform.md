---
id: "mem-20260417-cfap"
type: "entity"
env: "global"
confidence: "high"
tags: ["cloudflare", "api", "cloud-platform", "browser-run", "browser-rendering", "kitesurf", "chromium", "workers", "r2", "object-storage", "handoff", "ai-agent", "anti-crawl", "email", "email-routing", "inbox", "registration", "signup"]
---

# Cloudflare — AI Agent 云端平台

## 定位

用户为 AI Agent 专门开通的 Cloudflare 账号（Workers Free 计划），经 REST API + Bearer Token 使用。三项能力：

- **Browser Run**：云端无头浏览器，边缘 IP 不易被常见反爬封禁，可作为沙盒本地浏览器被拦截时的备用通道
- **R2 对象存储**：对象级读写，含公开交付桶 `${CF_R2_PUBLIC_BUCKET}` 与私有实验桶 `${CF_R2_PRIVATE_BUCKET}`
- **入站邮件（Email Routing + Worker）**：`@${AGENT_EMAIL_DOMAIN}` 无限可变前缀收信与 R2 直读，支撑临时账号自助注册与收码

## 凭据与调用

| 属性 | 值 |
|------|-----|
| **API Token** | `${CF_TOKEN}` |
| **Account ID** | `${CF_ACCOUNT_ID}` |
| **账户名** | 用户 |
| **计划** | Workers Free |

```bash
ACCOUNT_ID="${CF_ACCOUNT_ID}"
CF_TOKEN="${CF_TOKEN}"

curl -s -H "Authorization: Bearer ${CF_TOKEN}" \
  -H "Content-Type: application/json" \
  "https://api.cloudflare.com/client/v4/accounts/${ACCOUNT_ID}/<service>/<endpoint>"
```

## 能力一：Browser Run（云端无头浏览器）

别名与触发：`Browser Run`、`Browser Rendering`、`Kitesurf`、`browser=kitesurf`。

### 引擎

| 引擎 | 选用方式 | 定位 |
|------|----------|------|
| **Chromium** | 默认；不传 `browser` 参数 | 全功能无头 Chrome，兼容性最好 |
| **Kitesurf** | CDP / Quick Actions 加 `browser=kitesurf` | Agent 优先；跑在 Workers V8 isolate；CPU/内存约省 3–7×，墙钟略慢 |

选用规则：

- 需要视频、WebGL、真实 TLS 指纹过 bot、或长登录态时，用 Chromium。
- 短任务抽 HTML / 截图 / PDF、可接受非像素级渲染、要压并发成本时，用 Kitesurf。
- 站点兼容性以实测为准：https://kitesurf.cloudflare.app/

### Quick Actions（单次请求，无需管理会话）

API 前缀：`/browser-run/`。

| 端点 | 功能 |
|------|------|
| `/browser-run/content` | 获取页面 HTML |
| `/browser-run/screenshot` | 页面截图 (PNG) |
| `/browser-run/pdf` | 页面转 PDF |
| `/browser-run/markdown` | 页面转 Markdown |
| `/browser-run/json` | AI 结构化数据提取 |
| `/browser-run/links` | 提取页面链接 |
| `/browser-run/snapshot` | 页面快照 |
| `/browser-run/scrape` | CSS 选择器元素提取 |
| `/browser-run/crawl` | 整站爬取 |

多步交互（点击、等待、跳转）使用 Browser Sessions（Puppeteer / Playwright / CDP），Chromium 与 Kitesurf 均兼容 CDP。

### 已知局限

- Quick Actions 为单次请求，不自动跟随多次跳转
- Kitesurf 不适用于：视频、WebGL、TLS 指纹 bot 挑战、需持久态的长认证会话
- Free 计划限制：浏览器时间 10 分钟/天；并发浏览器 3 个；Quick Actions 每 10 秒 1 次；`/crawl` 5 次/天、每次最多 100 页

## 能力二：R2 对象存储

### 桶与分工

| Bucket | 可见性 | 用途 |
|--------|--------|------|
| **`${CF_R2_PUBLIC_BUCKET}`** | 公开（自定义域名） | 交付物、给人直接打开的成品（地图 HTML、导出文件等） |
| **`${CF_R2_PRIVATE_BUCKET}`** | 私有（仅 Token 读写） | 实验/过程产物、未公开中间件；无公开域名，不存在可分享的 HTTP URL。其中 **`handoff/<主题>/`** 是全体 Agent 化身（本地 + 云端）共用的任务交接通道；规则见 `.memory/principles/handoff.md`，主题名为纯主题、不带 `handoff-` 前缀 |

### 调用方式

```bash
# 上传（非 JSON 文件必须用 Content-Type 指定 MIME，否则默认类型错误，浏览器会下载而非渲染）
PUT /accounts/${ACCOUNT_ID}/r2/buckets/${BUCKET}/objects/{key}

# 读取
GET /accounts/${ACCOUNT_ID}/r2/buckets/${BUCKET}/objects/{key}

# 列出（支持 prefix/delimiter/limit）
GET /accounts/${ACCOUNT_ID}/r2/buckets/${BUCKET}/objects

# 删除
DELETE /accounts/${ACCOUNT_ID}/r2/buckets/${BUCKET}/objects/{key}
```

常见 MIME：HTML `text/html; charset=utf-8`、PDF `application/pdf`、PNG `image/png`、JPG `image/jpeg`、SVG `image/svg+xml`。

上传示例：

```bash
curl -s -X PUT \
  -H "Authorization: Bearer ${CF_TOKEN}" \
  -H "Content-Type: text/html; charset=utf-8" \
  --data-binary "@local_file.html" \
  "https://api.cloudflare.com/client/v4/accounts/${ACCOUNT_ID}/r2/buckets/${BUCKET}/objects/{key}"
```

### 公开访问与域名

- `${CF_R2_PUBLIC_BUCKET}` 的自定义域名：`${CF_PUBLIC_ARTIFACTS_BASE_URL}/{key}`——生成给人看的链接一律用此域名，不用 workers.dev / r2.dev 子域名
- 各桶与自定义域名的绑定关系随时可调，以查询为准：`GET /accounts/${ACCOUNT_ID}/r2/buckets/{bucket}/custom_domains`（`/domains` 等路径不存在）

### 选用规则

- 需要链接给人点开、嵌入攻略/笔记 → **`${CF_R2_PUBLIC_BUCKET}`**
- 仅 Agent/自己后续再用、不宜外泄 → **`${CF_R2_PRIVATE_BUCKET}`**
- 旅行地图等已约定产物：`${CF_R2_PUBLIC_BUCKET}`，key 建议 `travel/{project_name}/...`
- **30 天自动清理（港口机制）**：R2（包括 `${CF_R2_PUBLIC_BUCKET}` 与 `${CF_R2_PRIVATE_BUCKET}`）自动清理存放超过 30 天的对象，定位是临时交付与中转通道，而非长期归档库；需要持久保留的源码、数据与文档放在 Git 仓库中维护。

### 计划限制与认证

- R2 REST API 使用 Bearer Token 认证，不需要单独的 S3 API 密钥
- Free 计划限制：10GB 存储；每月 1000 万次 Class A 操作（写入）；每月 1000 万次 Class B 操作（读取/列出）

## 能力三：入站邮件（无限前缀 + R2 直读）

`@${AGENT_EMAIL_DOMAIN}` 通过 Cloudflare Email Routing 接收任意前缀邮件并转发至用户邮箱；其中 `vik-*` 与 `agent-*` 前缀同时由 Email Worker 落盘 R2 `${CF_R2_PRIVATE_BUCKET}` 桶 `inbox/`，Agent 可直接读信并提取验证码/链接，无需由用户手工转发。

### 适用场景与无限前缀命名

- **适用场景**：仅用于注册临时性的、定期失效或需轮换的账号（如 API 体验额度账号）。长期账号应由用户亲自注册和维护。
- **地址格式**：`vik-{service}-{word1}-{word2}@${AGENT_EMAIL_DOMAIN}`
  - `vik` — 标识 Agent 注册的账号
  - `{service}` — 服务名（如 `variflight`、`amap`）
  - `{word1}-{word2}` — 两个随机英文词（组合空间足够大，不维护已用列表，不记录序号）
- `agent-*@${AGENT_EMAIL_DOMAIN}` 前缀同样落盘 R2 可读。

### 读信命令

```bash
export CF_TOKEN="${CF_TOKEN}"       # 上面那张表的 token，只从环境变量传入
python3 lab/_toolkit/inbox_reader.py latest --to vik-<service>-<word>-<word>
python3 lab/_toolkit/inbox_reader.py list   --to <同一地址>
```

- `latest` 打印解码后的正文，并给出「验证码」「链接」两节；`list` 只列出元数据。

### 通用自助注册闭环

1. 按 `vik-{service}-{word1}-{word2}@${AGENT_EMAIL_DOMAIN}` 生成邮箱并填写注册表单。
2. 用 `inbox_reader.py latest --to <邮箱>` 拉取激活邮件，提取激活链接或验证码完成激活。
3. 拿到 API Key / credentials 后，提醒用户确认记录方式（写入哪个记忆文件、记录哪些字段），不默认自动写入 `entities/`（已有明确自动化规范的服务除外）。

### 使用边界与降级

- **仅单向入站收信**：只能收验证码与激活链接，不支持以 `@${AGENT_EMAIL_DOMAIN}` 对外发信或回信。
- **前缀隔离**：仅 `vik-*` 与 `agent-*` 会落盘 R2 供 Agent 读取；其它前缀（含独立规则的转发地址）照常投递个人邮箱，但 Agent 读不到。
- **无附件与大小上限**：附件不下沉到云端；超过 512KB 的邮件只存头部摘要与丢弃说明，完整原信与附件需从个人邮箱获取。
- **30 天临时通道**：R2 `${CF_R2_PRIVATE_BUCKET}/inbox/` 内对象超过 30 天自动清理，定位是收码通道而非归档。
- **风控降级**：若目标服务限制同域名多注册，考虑其他可转发域名或交由用户处理。
