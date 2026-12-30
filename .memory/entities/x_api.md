---
id: "mem-20261127-x-api"
type: "entity"
env: "global"
confidence: "high"
tags: ["API", "X", "Twitter", "推特", "舆情", "推文", "搜索", "x_api", "数据源"]
---

# X (Twitter) API v2 REST

## 基本信息
- **服务商**: X Corp.
- **覆盖范围**: X 平台全量公开帖子（含历史归档与近 7 天搜索）、用户资料、时间线、引用/转发/点赞关系、趋势与新闻（App-only 仅限公开数据）
- **API 文档**: https://docs.x.com/
- **控制台**: https://console.x.com

## 认证与权限边界
- **凭证字段**: `X_BEARER_TOKEN`
- **存储位置**:
  - 运行时读取：`BASE_PATH_TOOLKIT/utils/keys.json`（由 `sync_toolkit` `filter_keys` 白名单同步，文档中不硬编码明文密钥）
  - 源头维护：`BASE_PATH_CODING/routine/utils/keys.json`
- **认证请求头**: `Authorization: Bearer <X_BEARER_TOKEN>`
- **只读边界**: App-only Bearer Token 仅支持只读公开数据，协议层不绑定个人账号身份，无法发推、回复、点赞、删除或访问私信/书签等用户态接口。

## 核心只读端点（`https://api.x.com/2`）

| 能力 | Method & Path | 核心参数 | 说明 |
|---|---|---|---|
| **近 7 天搜帖** | `GET /2/tweets/search/recent` | `query`, `max_results` (`10`–`100`), `start_time`/`end_time`, `sort_order` | `sort_order` 可选 `relevancy` / `recency` |
| **全量历史搜帖** | `GET /2/tweets/search/all` | `query`, `max_results` (`10`–`500`), `start_time`/`end_time`, `next_token`, `sort_order` | 覆盖全量归档；默认 `max_results=10` |
| **单帖 / 批量取帖** | `GET /2/tweets/{id}` / `GET /2/tweets` | `ids`, `tweet.fields`, `expansions=author_id`, `user.fields` | 批量最多 100 条/次 |
| **用户资料与发帖** | `GET /2/users/by/username/{username}` / `GET /2/users/{id}/tweets` | `user.fields`, `tweet.fields`, `max_results`, `pagination_token` | 先换算 `id` 再拉时间线 |

常用检索算符：`from:<handle>`、`lang:zh`、`-is:retweet`、`has:links`、引号精确短语；时间范围必须使用 ISO-8601 UTC 参数 `start_time` / `end_time`（如 `2026-10-01T00:00:00Z`），不要在 `query` 里写 `since:` / `until:`。

## 计费与成本控制
- **按量计费（Pay Per Use）**: 取消固定月费，预付费余额制；**读帖 `$0.005`/条**、**读用户资料 `$0.010`/条**。
- **24 小时去重**: 同一资源在 24 小时 UTC 窗口内重复读取仅计费一次。
- **余额有效期规则**: 赠送/活动免费额度（Free Credits）设有到期日，扣费时优先消耗；**自充现金余额（Purchased/Prepaid Credits）永不过期**。
- **账户风控配置**: 在控制台设置周期花费上限（Spend cap）并按需配置 `Auto recharge`；调用时默认 `max_results=10`，禁止多路并发盲搜。

## 注意事项
- **必须传 `max_results >= 10`**：X API v2 搜索端点要求 `max_results` 下限为 `10`（否则报 400）。
- **噪声去重**：统计舆情分布或数量时按独立 `author_id` 去重，避免被低粉刷帖或重复搬运扭曲。
- **不可用端点**：App-only Bearer Token 调用 `/2/users/me`、书签、私信等用户态端点会直接返回 `401`/`403`。

## 调用示例
```python
import json, os, urllib.parse, urllib.request

keys_path = os.path.join(BASE_PATH_TOOLKIT, "utils", "keys.json")
with open(keys_path, "r", encoding="utf-8") as f:
    bearer = json.load(f)["X_BEARER_TOKEN"]

params = urllib.parse.urlencode({
    "query": "AI Agent lang:zh -is:retweet",
    "max_results": 10,
    "tweet.fields": "created_at,public_metrics,author_id",
})
req = urllib.request.Request(
    f"https://api.x.com/2/tweets/search/recent?{params}",
    headers={"Authorization": f"Bearer {bearer}"},
)
with urllib.request.urlopen(req, timeout=15) as resp:
    print(resp.read().decode("utf-8"))
```
