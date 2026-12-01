---
id: "mem-20261201-laws"
type: "entity"
env: "global"
confidence: "high"
tags: ["API", "law-star", "法律之星", "法律法规", "法条", "司法解释", "地方法规", "法律检索", "法条核验", "合规", "数据源"]
---

# 法律之星（中国法律法规与法条检索）

检索中国大陆法律法规目录、语义查找法条、按条号精确取原文、查历史时点生效版本或核验法条引用准确性时使用。

## 基本信息
- **服务商**: 法律之星（Law-Star）
- **站点**: https://www.law-star.com
- **开放平台（套餐/订单/消耗明细）**: https://open.law-star.com
- **服务端点**: `https://api.law-star.com/mcp/point`
- **协议**: MCP Streamable HTTP（直接发 JSON-RPC 2.0 `POST` 请求即可，无需启动 MCP 客户端；`Mcp-Session-Id` 非必需）

## 认证
- **API Key**: `{your_api_key}`（需按开放平台指引自行申领）
- **认证方式**: HTTP Header `Authorization: Bearer {api_key}`
- **连通性与余额验证（不扣积分）**: 调用 `tools/call` -> `law_point_balance`（`arguments: {}`），返回 `remainPoints` 与 `requestTime`
- 完整 Key 只写在私有记忆；对话、日志、skill、公开仓库里只允许掩码（如 `868d…8029`）

## 调用方式
本地与云端化身均直接通过 HTTPS `POST` 调用 JSON-RPC 2.0 接口（云端沙盒出站需带 `Google-Agent` User-Agent 头）。

```text
POST https://api.law-star.com/mcp/point
Content-Type: application/json
Accept: application/json, text/event-stream
Authorization: Bearer {api_key}

Body:
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "<工具名>",
    "arguments": {...}
  }
}
```

成功时 HTTP 200，响应为 `{"jsonrpc":"2.0","id":1,"result":{"error":false,"content":[{"type":"text","text":"<JSON字符串>"}],"isError":false}}`，解析 `result.content[0].text` 即可得到业务 JSON。可用 `method: "tools/list"` 获取实时工具列表与 schema。

## 工具清单（共 7 个）

| 场景 | 工具名 | 必填参数 | 可选参数 / 说明 |
|---|---|---|---|
| 查询剩余积分（免费，不扣分） | `law_point_balance` | 无 | 返回 `remainPoints`、`requestTime` |
| 按关键词查法规目录（核对全称与时效） | `law_statute_list` | `title` | `depName`（地域或部门，如 `"北京"`、`"人力资源社会保障部"`）；仅返回目录，不含正文 |
| 单组语义检索法条 | `law_semantic_search` | `text`, `area` | `keyword`（法规标题，空格分隔 AND）、`timeliness`（`"是"` 默认现行有效 / `"全部"` 含已修改/已失效） |
| 批量语义检索法条（最多 5 组） | `law_article_recognition` | `queries` | `queries` 每项含 `text`, `area`, 可选 `keyword`；全局可选 `timeliness`（`"是"` / `"全部"`） |
| 单条按法规名+条号取原文 | `law_semantic_clause` | `text`, `tiao` | `area`（默认 `"全国"`）、`checkTime`（`yyyyMMdd`，查历史时点生效版本） |
| 批量按法规名+条号取原文（最多 5 组） | `law_law_reference` | `queries` | `queries` 每项含 `text`, `tiao`；全局可选 `area`（默认 `"全国"`）、`checkTime`（`yyyyMMdd`） |
| 批量核验法条引用准确性（最多 5 组） | `law_hallucination_check` | `queries` | `queries` 每项含 `keyword`, `tiao`, `text`（待核验正文）；返回 `exactResults` + `semanticResults` 供人工/Agent 比对 |

## 检索与引用规则

1. **地域硬过滤**：`area` 默认 `"全国"` 仅含国家层面法规，查地方性法规必须传省/市名（如 `"北京"`、`"深圳"`）。支持空格拼接并集（如 `"全国 北京"`，**不能用逗号**）；语义检索建议按地域拆成多组调用，避免单一地域挤占 10 条名额。
2. **先定全称再取条文**：不确定法规完整名称时，先调 `law_statute_list` 确认全称与时效，再填 `keyword` 或用 `law_semantic_clause` / `law_law_reference` 取条文。
3. **返回结果去重筛选**：按条号查询会返回 1~10 条匹配（可能含同名司法解释或 `"第二条"` / `"二"` 重复条目），引用前必须按 `lawName` + `rawnumber` 精确核对，不能默认第一条就是目标法规。
4. **历史版本（`checkTime`）判断**：`checkTime` 仅约束“条文在该日期有效”，结果中的 `timeliness` 仍是该法规**当前**时效状态；判断某时点是否有效，以目标法规是否出现在结果中为准。
5. **严禁脑补**：返回 `msg: "未查询到符合条件的结果"` 时，调整检索条件或如实告知未查到，禁止用模型记忆补全法条。
6. **数据来源标注**：向用户呈现法规或法条结果时注明 `数据来源：法律之星（https://www.law-star.com）`；转述积分余额时注明 `数据来源：法律之星开放平台（https://open.law-star.com）`。

## 示例

```python
import json
import requests

headers = {
    "Authorization": "Bearer {your_api_key}",
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
}
payload = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
        "name": "law_point_balance",
        "arguments": {},
    },
}
resp = requests.post("https://api.law-star.com/mcp/point", headers=headers, json=payload)
data = json.loads(resp.json()["result"]["content"][0]["text"])
```
