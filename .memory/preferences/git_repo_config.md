---
id: "mem-20261224-git1"
type: "preference"
env: "global"
confidence: "high"
tags: ["git", "github", "仓库", "filemode", "clone", "init", "resilio"]
---

# Git 仓库配置偏好

适用于所有计算节点（本地多设备经 Resilio Sync 同步 `BASE_PATH_CODING`，以及云端沙盒中的 Git 仓库）。

## 1. `core.filemode` 依赖全局，不自包含

- **全局层**：各节点的全局 `~/.gitconfig` 统一配置 `core.filemode = false`，避免跨操作系统 / 文件系统同步产生无意义的权限位 diff。
- **仓库层**：所有 Git 仓库的本地 `.git/config` **不保留** `core.filemode`（保持 `<unset>`），统一继承全局配置，不做单仓库自包含。

## 2. 新建、克隆与批量对齐动作

- 在本机或云端执行 `git clone` / `git init` 时，Git 会探测文件系统并自动向 `.git/config` 写入本地 `core.filemode`（POSIX 文件系统上为 `true`，直接覆盖全局 `false`）。
- 每次 `git clone` 或 `git init` 完成后，必须立即执行：
  ```bash
  git config --local --unset core.filemode
  ```
- 执行批量对齐或巡检时：
  1. **前置检查**：先核验当前节点的全局配置 `git config --global --get core.filemode` 是否为 `false`；若未配置或非 `false`，先设为 `false`（`git config --global core.filemode false`）。
  2. **清理仓库本地项**：对存在本地 `core.filemode`（无论 `true` 还是 `false`）的仓库执行 `git config --local --unset core.filemode`，恢复对全局配置的依赖。
