---
id: "mem-20260211-git1"
type: "principle"
env: "cloud"
confidence: "high"
tags: ["git", "sandbox", "physics", "credentials", "token"]
---

# 云端 Git 与环境物理规则

云端沙盒共用的 Git、目录与凭据显示规则以本文件为唯一主位置；各平台沙盒条目只记录平台独有差异并引用本文件。

## Git 通用规则

- **路径与仓库核对**：优先使用相对路径（绝对路径同样有效）；云端默认工作目录与记忆仓库挂载点可能分离。多仓库环境下每次执行 Git 操作前确认 `pwd` 与 `git remote -v`，并始终传入 `GIT_TERMINAL_PROMPT=0`。
- **分支规则**：主分支始终是 `main`，不推送到 `master`。
- **同步顺序**：修改、提交或推送前先执行 `git pull origin main --rebase`，避免多节点冲突。
- **安全配置**：遇到 `dubious ownership` 错误时，运行 `git config --global --add safe.directory <path>`。
- **体积边界**：大文件不直接提交到 Git 仓库。

## 凭据与显示规则

- **不凭终端显示判断完整性**：部分云平台会对长 token/secret 自动视觉脱敏（如 `[REDACTED:...]`），另有平台会原样回显（须由 Agent 自行掩码）。验证 token 完整性时使用 Python `repr()` 或实际 API 调用。
- **不从对话上下文引用长 token**：上下文压缩会截断长字符串。

## 标准操作序

1. 核对 `pwd`、`git remote -v` 与当前分支（`main`）
2. 执行 `GIT_TERMINAL_PROMPT=0 git pull origin main --rebase`
3. 变更完成后 `git add` / `git commit` / 推送（推送受限平台按对应沙盒条目走兜底方案）
