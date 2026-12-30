---
id: "mem-20260509-zai-sandbox"
type: "principle"
env: "cloud"
confidence: "high"
tags: ["git", "repo", "sandbox", "zai", "分离", "workspace", "持久化", "架构"]
---

# z.ai 沙盒环境架构

通用 Git 与凭据显示规则见 `.memory/principles/git_and_env_physics.md`；本文件仅记录 z.ai 独有差异。

## 目录结构与环境属性

```text
/home/z/
├── .venv/                            ← Python 虚拟环境（uv + pyproject.toml/uv.lock）
└── my-project/                       ← 工作目录（本地 git repo → repo.tar 持久化）
    ├── .git/                         ← 纯本地，无远程
    ├── backup/                       ← 自定义 skill 备份（git-tracked → 进 tar）
    ├── projects/                     ← 长期项目目录（git-tracked → 进 tar）
    ├── download/                     ← 产出物 + 港口（清理归集 + 过期清理）
    ├── upload/ / scripts/ / tool-results/  ← 临时工作目录
    ├── skills/                       ← 平台技能（.gitignore 排除，每次重置为默认）
    └── agent-workspace/              ← 记忆系统仓库（独立 .git，远程记忆仓库）
        ├── .memory/
        ├── lab/
        ├── README.md
        └── WAKEUP.md
```

- **出站 CDN 封锁**：出口 IP 被部分 CDN（Akamai、Fastly）拒绝，`curl` 裸连返回 403 或超时；实际改用 `z-ai` `web_search` CLI（远端 IP）+ `agent-browser`（可直连部分站点提取正文）。无 autoglm 工具链。
- **平台调度**：内置 cron，通过 wake-memory cron 周期执行 `git pull --rebase`。

## 持久化机制：`repo.tar`

`/home/z/my-project/` 是唯一可靠持久区，会话结束时平台将其 **git 仓库**打包为 `repo.tar`，新会话解压恢复：

- **只有 git 已 commit 的文件才会进入 tar**，未 commit 的修改与新文件会丢失。
- `.gitignore` 排除的目录（如 `skills/`）每次重置为平台默认值，不包含在 tar 中。
- `/home/z/` 下其余目录（`.venv/`、`.cache/`、`.bun/`、`.npm/` 等）在重置时可能丢失，不存放有价值的产出物。
- `.env` 会被沙盒重置，不可用于持久存储凭据。

| 内容 | 持久化方法 |
|------|------------|
| 自定义 skills | 存入 `backup/` 并 commit 进 git；每次 session 由 cron `cp -r backup/* skills/` 恢复 |
| 长期项目 | 存入 `projects/` 并 commit 进 git |
| 记忆系统 | `agent-workspace/` 独立仓库，经 `git pull` 与 GitHub 同步 |
| 产出物 | `download/` 会被清理港口归集和过期清理，不保证长期存在（清理 cron 须在 exclude-dirs 排除 `backup/`、`projects/`） |

## 双仓库强制分离

| 仓库 | 路径 | 远程 | 允许提交的内容 |
|------|------|------|----------------|
| 工作目录 | `/home/z/my-project/` | 无（纯本地） | `backup/`、`projects/`、临时数据、实验产出；`projects/` 下可有独立 git 仓库 |
| 记忆系统 | `/home/z/my-project/agent-workspace/` | 远程记忆仓库 | 整个仓库（`.memory/`、`lab/`、`README.md`、`WAKEUP.md` 等） |

## 专属执行红线

1. 项目级产出只在工作目录 Git 中提交，不提交到记忆系统仓库。
2. 操作记忆系统仓库前必须先 `cd /home/z/my-project/agent-workspace`，并按 `.memory/principles/git_and_env_physics.md` 核对 `git remote -v`。
3. 沙盒对 `[REDACTED:github_token]` 等模式做脱敏拦截，记忆文件中的明文 token 无法被直接读取。
