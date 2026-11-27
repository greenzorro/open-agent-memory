---
id: "mem-20261127-github-api"
type: "entity"
env: "global"
confidence: "high"
tags: ["API", "GitHub", "开源", "仓库", "Issue", "PR", "Release", "源码", "数据源"]
---

# GitHub REST API（只读调研）

## 基本信息
- **服务商**: GitHub
- **覆盖范围**: 开源仓库元数据（Star/Fork/更新时间）、Release 变更记录、目录与源码文件内容、Issue/PR 讨论与全站代码/仓库检索
- **文档**: https://docs.github.com/rest
- **Base URL**: `https://api.github.com`

## 认证与限额
- **必需请求头**:
  - `Accept: application/vnd.github+json`
  - `X-GitHub-Api-Version: 2022-11-28`
  - `User-Agent: YourAppName`
- **频率限制**:
  - **免认证直连**：`60 次/小时`（按出口 IP 计）
  - **携带 Token 认证**：`5,000 次/小时`（可选读取环境变量 `GH_TOKEN` 或 `GITHUB_TOKEN`，加头 `Authorization: Bearer <token>`；禁止硬编码写入文件）

## 核心只读端点

| 能力 | Method & Path | 说明 |
|---|---|---|
| **仓库概况** | `GET /repos/{owner}/{repo}` | 查活跃度、`stargazers_count`、`pushed_at`、`default_branch`、License |
| **最新 Release** | `GET /repos/{owner}/{repo}/releases/latest` | 查最新版本号与 Release Notes |
| **读文件 / 目录** | `GET /repos/{owner}/{repo}/contents/{path}` | 读具体文件（加头 `Accept: application/vnd.github.raw+json` 直接返回原文）或目录列表 |
| **搜仓库** | `GET /search/repositories?q=...&sort=stars` | 按语言/Star/关键词检索开源项目 |
| **搜 Issue/PR** | `GET /search/issues?q=repo:{owner}/{repo}+...` | 查已知 Bug、报错讨论或 PR 进度 |

## 调用示例
```python
import json, os, urllib.request

headers = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "YourAppName",
}
token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
if token:
    headers["Authorization"] = f"Bearer {token}"

req = urllib.request.Request("https://api.github.com/repos/akfamily/akshare", headers=headers)
with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read().decode("utf-8"))
    print(data["full_name"], data["stargazers_count"], data["pushed_at"])
```
