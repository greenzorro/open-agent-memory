---
id: "mem-20261127-zhihu-api"
type: "entity"
env: "global"
confidence: "high"
tags: ["API", "知乎", "知乎搜索", "全网搜索", "热榜", "知乎直答", "zhihu", "search", "数据源"]
---

# 知乎数据开放平台 (Zhihu Open Platform) API

## 基本信息
- **服务商**: 知乎 (Zhihu)
- **覆盖范围**: 知乎站内问答/文章/热榜/创作者数据，以及融合全网权威信源的 AI 搜索与知乎直答
- **官网与文档**: https://developer.zhihu.com/docs?key=authorization
- **控制台**: https://developer.zhihu.com/profile

## 认证与凭证管理
- **凭证字段**: `ZHIHU_ACCESS_SECRET`
- **存储位置**:
  - 运行时读取：`BASE_PATH_TOOLKIT/utils/keys.json`（由 `sync_toolkit` `filter_keys` 白名单同步，文档中不硬编码明文密钥）
  - 源头维护：`BASE_PATH_CODING/routine/utils/keys.json`
- **认证请求头**:
  - `Authorization: Bearer <ZHIHU_ACCESS_SECRET>`
  - `X-Request-Timestamp: <unix_seconds>`（秒级 Unix 时间戳，与服务端时间差不得超过 10 分钟）
  - `Content-Type: application/json`

## 接入方式

### 1. REST API
常用核心端点：

| 能力 | Method & URL | 核心参数 | 备注 |
|---|---|---|---|
| **额度查询** | `GET https://developer.zhihu.com/api/v1/quota` | `APIIDs`（可选，逗号分隔） | **零消耗**，返回各接口 `TotalQuota` / `TotalUsed` / `RemainingQuota` |
| **知乎搜索** | `GET https://developer.zhihu.com/api/v1/content/zhihu_search` | `Query`（必填）, `Count`（默认/最大 10）, `SortBy` | `SortBy` 支持 `CommentCount`/`VoteUpCount`/`EditTime`/`CreateTime`，格式 `字段:方向:(min,max)`；`HasMore` 当前固定 `false` |
| **全网搜索** | `GET https://developer.zhihu.com/api/v1/content/global_search` | `Query`（必填）, `Count`（默认 10/最大 20）, `Filter`, `SearchDB`（`all`/`realtime`/`static`） | `Filter` 支持 `host==`、`publish_time>=` 与大写 `AND`/`OR`；`host=="zhihu.com"` 需改用 `zhihu_search` |
| **知乎热榜** | `GET https://developer.zhihu.com/api/v1/content/hot_list` | `Limit`（默认/最大 30） | 返回热榜问题与文章及 `Url` / `Summary` |
| **知乎直答** | `POST https://developer.zhihu.com/v1/chat/completions` | `model`, `messages`, `stream` | OpenAI 兼容格式（路径无 `/api`）；模型支持 `zhida-fast-1p5`、`zhida-thinking-1p5`、`zhida-agent` |

其他已开放能力：`question_discovery`（问题推荐/问题回答）、`creator`（我的创作全文/评论/账号与单篇数据）、`knowledge`（知识库列表/上传/检索，需先登录 `https://zhida.zhihu.com/repositories/square` 初始化）、`tools`（PDF 解析 / PPT 生成）、`user_data`（本人创作/关注/收藏，若代查他人需另行申请知乎 OAuth）。

### 2. 知乎 MCP
- **地址**: `https://developer.zhihu.com/api/mcp/v1`（Streamable HTTP）
- **鉴权**: Header `Authorization: Bearer <ZHIHU_ACCESS_SECRET>`
- **内置工具**: `zhihu_search`、`global_search`、`hot_list`、`zhida`

### 3. Zhihu CLI & Skills
- 官方 Skill 包：`https://developer-cdn.zhihu.com/zhihu-cli/releases/stable/skill/zhihu-cli-skill.zip`（凭证默认写入系统密钥串，如 macOS Keychain）

## 配额与计费规则
- **重置周期**: 每日北京时间 `00:00` 重置，不结转；账号下多个 `Access Secret` 共享同一配额池（最多 20 个）。
- **实名档位说明**: 未实名认证账号为低额度档位；完成控制台「实名认证」可解锁高额度档位：

| API ID | 名称 | 每日免费额度（已实名） | 未实名档位 | 超额单价（元/千次） |
|---|---|---:|---:|---|
| `zhihu_search` | 知乎搜索 | `5,000` | `10` | 20 元 |
| `global_search` | 全网搜索 | `5,000` | `10` | 5 元 |
| `zhida_openai` | 直答 | `100` | `2` | 20 元 |
| `hot_list` | 热榜 | `100` | `2` | 10 元 |
| `question_discovery` | 问题发现 | `100` | `10` | 20 元（问题回答） |
| `creator` | 创作能力 | `500` | `10` | 10 元 |
| `knowledge` | 知识库 | `500` | `10` | 1–10 元 |
| `tools` | 小工具 | `10` | `2` | — |
| `user_data` | 知乎用户数据 | `10,000` | `1,000` | 10 元 |

- **扣费顺序**: 先扣每日限免额度，用完后依次扣**体验余额**（支持盐粒兑换）、**充值余额**（余额不足报错不执行，鉴权/参数错误/限流不计费）。

## 注意事项
- **必须传秒级时间戳**：除 `Authorization` 外，REST API 还强校验 `X-Request-Timestamp`（10 分钟有效期窗口）。
- **HTTP 状态与业务错误码**: 常见错误码 `0`（成功）、`10001`（参数错误）、`20001`（鉴权失败）、`30001`（频控或限额耗尽）、`90001`（内部错误）。
- **直答 URL 路径差异**: 其他接口前缀为 `/api/v1/...`，直答为 `https://developer.zhihu.com/v1/chat/completions`。

## 调用示例（零消耗查额度）
```python
import json, os, time, urllib.request

# BASE_PATH_TOOLKIT 指向当前环境的工具包根目录
keys_path = os.path.join(BASE_PATH_TOOLKIT, "utils", "keys.json")
with open(keys_path, "r", encoding="utf-8") as f:
    secret = json.load(f)["ZHIHU_ACCESS_SECRET"]

req = urllib.request.Request(
    "https://developer.zhihu.com/api/v1/quota",
    headers={
        "Authorization": f"Bearer {secret}",
        "X-Request-Timestamp": str(int(time.time())),
        "Content-Type": "application/json",
    },
)
with urllib.request.urlopen(req, timeout=15) as resp:
    print(resp.read().decode("utf-8"))
```
