---
id: "mem-20261127-openalex"
type: "entity"
env: "global"
confidence: "high"
tags: ["API", "OpenAlex", "论文", "学术", "文献", "引用", "自然科学", "research", "数据源"]
---

# OpenAlex API

## 基本信息
- **服务商**: OurResearch (OpenAlex)
- **覆盖范围**: 全学科 2.5 亿+ 学术文献、作者、期刊、机构、概念与完整引用网络（补足 arXiv 只覆盖预印本的短板，尤其适合按被引次数筛选自然科学奠基性文献）
- **文档**: https://docs.openalex.org/
- **控制台**: https://openalex.org/settings/api-key
- **Base URL**: `https://api.openalex.org`

## 认证与预算策略
- **凭证字段**: `OPENALEX_API_KEY`
- **存储位置**:
  - 运行时读取：`BASE_PATH_TOOLKIT/utils/keys.json`（由 `sync_toolkit` `filter_keys` 白名单同步，文档中不硬编码明文密钥）
  - 源头维护：`BASE_PATH_CODING/routine/utils/keys.json`
- **认证方式**: URL Query 参数传 `api_key=<OPENALEX_API_KEY>`
- **每日预算**:
  - 携带个人免费 Key：独立 **`$1/天`** 免费预算（按次计扣，如单次检索约 `$0.001` ≈ 约 1,000 次/天）。
  - 未传 Key 降级：按请求出口 IP 共享每日 `$0.10` 免费预算（`mailto` 参数不再单独提额）。

## 核心端点

| 能力 | Endpoint | 常用参数 | 说明 |
|---|---|---|---|
| **检索文献** | `GET /works` | `search`, `filter`, `sort`, `per-page`, `select`, `api_key` | 按关键词搜或用 `filter=cited_by_count:>100,is_oa:true,publication_year:2020-2026` 精筛，常配 `sort=cited_by_count:desc` |
| **作者 / 期刊 / 机构** | `GET /authors` / `/sources` / `/institutions` | `search`, `filter`, `per-page`, `api_key` | 按学者、期刊或科研机构检索统计指标 |
| **单篇详情 / 引用追踪** | `GET /works/{id}` | `select`, `api_key` | 可查 `referenced_works`（参考文献）与 `cited_by_api_url`（施引文献） |

- 使用 `select=` 只取必要字段（如 `id,title,publication_year,cited_by_count,open_access,doi`）可显著减少返回体积并提升响应速度。

## 调用示例
```python
import json, os, urllib.parse, urllib.request

keys_path = os.path.join(BASE_PATH_TOOLKIT, "utils", "keys.json")
with open(keys_path, "r", encoding="utf-8") as f:
    api_key = json.load(f)["OPENALEX_API_KEY"]

params = urllib.parse.urlencode({
    "search": "attention is all you need",
    "filter": "is_oa:true",
    "sort": "cited_by_count:desc",
    "per-page": 3,
    "select": "id,title,publication_year,cited_by_count,doi",
    "api_key": api_key,
})
req = urllib.request.Request(
    f"https://api.openalex.org/works?{params}",
    headers={"User-Agent": "YourAppName contact@example.com"},
)
with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read().decode("utf-8"))
    for w in data["results"]:
        print(w["publication_year"], w["cited_by_count"], w["title"])
```
