---
id: "mem-20261003-agentmore-sandbox"
type: "principle"
env: "cloud"
confidence: "high"
tags: ["agentmore", "agent-more", "清言", "sandbox", "沙盒", "平台特征", "限制", "cron", "会话隔离", "阿里云", "出网", "墙外", "k8s", "pod"]
---

# Agent More 沙盒环境特征与限制

通用 Git 与凭据显示规则见 `.memory/principles/git_and_env_physics.md`；本文件仅记录 Agent More（智谱清言 Agent 功能）独有差异。

## 基础设施与权限

- 阿里云北京 Serverless K8s（Alibaba Cloud Linux，hostname `${SANDBOX_HOSTNAME}`）；运行用户 `z`，**无 sudo/elevated 权限**。
- 平台对长 token/secret 做视觉脱敏（显示为 `[REDACTED:github_token]`）。
- Bash 工具单次执行超时上限 10 分钟。
- 持久 shell 的 `cwd` 不跨调用保持：使用 `git -C` 或绝对路径，不依赖上一条 `cd`。

## 生命周期与持久化

- **容器可弃、逻辑会话持续**：Pod 可能被整体替换，会话状态由控制平面重水化；随会话实例重置的只有**进程与 RAM**（对话上下文、运行中进程、uptime），文件系统跨实例保留。
- **持久化边界**：`/home/z` 整体跨会话存活（含 `my-project`、`.venv`、`.uvcache`、`Drive` 等），`/tmp` 为易失区；venv、缓存与后台产物一律放 `/home/z`（例如 `UV_CACHE_DIR=/home/z/.uvcache`）。

```text
/home/z/
├── Drive/                        ← 平台云盘挂载（notebook/screenshots/workspace）
└── my-project/                   ← 唯一工作区（无 .git）
    ├── AGENTS/SOUL/USER/IDENTITY/TOOLS.md
    ├── agent-workspace/          ← 记忆仓库（独立 .git，远程 ${MEMORY_REPO}）
    ├── projects/ skills/ lab/ download/ upload/
    ├── .env                      ← 内建 sqlite DATABASE_URL
    └── db/custom.db
```

- 与 z.ai 差异：`my-project/` 下**没有 `.git`**，不适用 `repo.tar` 打包机制；重要数据仍建议进记忆仓库或 `Drive`。

## Cron 定时任务

- cron 实例与主会话同 Pod、共享 `/home/z` 文件系统与工具权限，但**完全无法访问主会话对话上下文**，一次性执行也不会在会话列表生成可见会话（结果以系统消息回传主对话）。
- **铁律**：cron prompt 必须完全自包含；跨任务传递上下文只能写文件。

## Python 环境与网关风暴应对

- 默认 Python 为 `/home/z/.venv`（编排层注入 `PATH` 首位，不在 `/etc/profile` 或 `~/.bashrc` 中）；系统 Python 受 PEP 668 保护，`pip --break-system-packages` 与 `uv --system` 均不可用。
- 装包统一使用 `uv pip install -p /home/z/.venv/bin/python`（配合 `UV_CACHE_DIR=/home/z/.uvcache` 断点续传）。
- **网关风暴（504 broken session）**：
  - 长命令（>30–45s）易触发 504 并连同 `setsid`/`nohup` 后台进程组一并清除，不可依赖后台安装。
  - 应对方式：拆小批（每批 <45s）+ 批间 `import` 验证 + 循环重试。
  - **504 可能掩盖已成功执行**：重试有副作用命令（`commit`、`append` 等）前先查状态（`log`/`status`/`diff`），勿盲目重跑。

## 网络环境与出网边界

- 出口为阿里云北京，默认无翻墙能力：`github.com` / `api.github.com` / `pypi.org` / `registry.npmjs.org` 可达；Google、YouTube、Telegram、OpenAI、HuggingFace、Medium 直连不通；`api.anthropic.com` 被 Cloudflare 按地区返回 403。
- 可用借道通道：`z-ai` CLI 的 `web_search` 与 `web-reader` 技能（远端出口）；需在 shell 直连墙外资源时自行配置代理。
- 登录/交互墙外账号与 Telegram 发消息为结构性缺口，移交具备相应能力的节点；不向用户建议租用 VPS/服务器。

## 记忆仓库规则

- 记忆仓库位于 `/home/z/my-project/agent-workspace/`（`Agent Vik <agent-vik@victor42.work>`，凭据由运行环境注入），仅在用户明确授权后写入；通用 Git 流程见 `.memory/principles/git_and_env_physics.md`。

## 专属执行红线

1. cron prompt 必须自包含，状态传递只走文件。
2. 长进程单次 Bash 不超过 10 分钟；超长任务分段执行或走 cron。
3. 504 后先查副作用状态再决定是否重试；不把持久文件放在 `/tmp`。
4. 不依赖持久 shell 的跨调用 `cwd`。
