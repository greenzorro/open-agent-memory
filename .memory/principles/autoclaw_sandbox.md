---
id: "mem-20260801-autoclaw-sandbox"
type: "principle"
env: "cloud"
confidence: "high"
tags: ["autoclaw", "sandbox", "沙盒", "git", "workspace", "限制", "平台特征", "翻墙", "出网", "借道", "代理", "墙外访问", "CDN封锁", "GFW"]
---

# Autoclaw 沙盒环境特征与限制

通用 Git 与凭据显示规则见 `.memory/principles/git_and_env_physics.md`；本文件仅记录 Autoclaw 独有差异。

## 目录结构与持久化

- 当前会话工作区：`/root/.openclaw-autoclaw/workspace/`
- 港口目录：`/root/.openclaw-autoclaw/workspace/artifacts/`、`DELIVERY/`（大体积文件优先放此处）
- 项目目录：`/root/.openclaw-autoclaw/workspace/projects/`
- 内置记忆：`/root/.openclaw-autoclaw/workspace/*.md`、`memory/`
- 记忆仓库：`/root/.openclaw-autoclaw/workspace/agent-workspace/`（独立 `.git`）
- 跨会话保留不确定，关键数据须提交到 Git 或明确保存；不要把最终交付物放到 `/tmp`、home、Desktop、Downloads 等工作区外路径。

## 网络与进程限制

- 长进程约 5 分钟后被 SIGTERM 终止。
- 沙盒到 GitHub HTTPS 连接不稳定，`git push`/`fetch` 易超时。
- 无 elevated 权限（不能 `apt-get install`），无 `pip`/`ensurepip`（须用 `uv` 或 `python3 -m venv`），PyPI 官方源易超时，安装 Python 包须使用清华镜像源。
- **出站 CDN 封锁**：出口 IP 被部分 CDN（Akamai、Fastly）的 Bot Management 默认拒绝，`curl` 裸连返回 403 或超时；自建 nginx 或 AWS ELB 站点通常不受影响。

## Git 平台适配

- **网络稳定配置**：设置 `git config --local http.version HTTP/1.1` 与 `git config --local http.postBuffer 52428800`，避免 HTTP/2 触发 `GnuTLS recv error (-110)`。
- `git push` 超时可用 GitHub REST API 兜底；API 直写远程后必须 `git fetch origin main` 同步本地 ref。
- 不要在 workspace 根目录执行 `git init`；仓库损坏时优先用 tarball 重建。
- 网络压测/验证使用 `--dry-run` 或临时分支，避免污染 `main`。
- **credential store 目录**：仓库 local `credential.helper` 指向 `/root/.openclaw-autoclaw/workspace/.git-credentials.d/git-credentials`。若目录被清理导致 `unable to get credential storage lock`，重建 `mkdir -p /root/.openclaw-autoclaw/workspace/.git-credentials.d`（认证实际走 remote URL 内嵌 token）。

## 工具与出网借道通道

- AutoGLM token 从本地服务获取：`http://127.0.0.1:18432/get_token`。
- AutoGLM 脚本位于 `~/.openclaw-autoclaw/skills/autoglm-*/`（远端出口，可穿透 CDN 封锁）。
- 无完整浏览器，无法与复杂 SPA 表单交互。
- 出口为阿里云北京（AS37963），默认无翻墙：Google/YouTube/Telegram/HuggingFace/OpenAI/xAI/Medium 直连不通（Telegram 与 Google 有 DNS 污染），Anthropic 系被 Cloudflare 返回 403，`api.github.com` 与国内站点直连正常。

| 通道 | 能力 | 限制 |
|------|------|------|
| AutoGLM `open-link` | 读取任意墙外网页正文（Medium、HuggingFace、arxiv 等） | 仅只读，不能登录/交互 |
| AutoGLM `websearch` | 搜索墙外内容 | 仅只读 |
| Cloudflare Browser Run | 云端浏览器渲染 JS 重页面（见 `.memory/entities/cloudflare_agent_platform.md`） | 免费 10 分钟/天，易触发 429 |
| 自建反代（`${SELF_HOSTED_PROXY}`） | 转发已配置的上游 API | 仅限已配置服务 |

- 信息获取类任务可经借道完成；墙外账号登录/交互与 Telegram 发消息为结构性缺口。

## 子 Agent 使用规则

- OpenClaw 内置 cron 系统，支持 `isolated` agentTurn 定时任务。
- 子 Agent 并发易触发模型/token 额度限制；关键路径任务由主线程直接执行，并预留失败兜底。

## 专属执行红线

1. 产出物优先放 `artifacts/` 或 `DELIVERY/`，不放在 workspace 外。
2. 对网络敏感操作预留 API 兜底方案，重要修改先本地 commit。
3. 平台对长 token 做视觉压缩，验证完整性与跨库操作遵守 `.memory/principles/git_and_env_physics.md`。
