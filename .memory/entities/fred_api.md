---
id: "mem-20261127-fred-api"
type: "entity"
env: "global"
confidence: "high"
tags: ["API", "FRED", "美联储", "宏观", "利率", "通胀", "CPI", "美债", "就业", "投资", "数据源"]
---

# FRED API（圣路易斯联储宏观经济数据库）

## 基本信息
- **服务商**: Federal Reserve Bank of St. Louis
- **覆盖范围**: 80 万+ 条美国及全球高频/月度/季度宏观经济序列（利率、美债收益率曲线、CPI/PCE 通胀、就业、货币供应 M2、GDP 等）
- **文档**: https://fred.stlouisfed.org/docs/api/fred/
- **控制台**: https://fredaccount.stlouisfed.org/apikeys
- **Base URL**: `https://api.stlouisfed.org/fred`

## 认证与凭证管理
- **凭证字段**: `FRED_API_KEY`
- **存储位置**:
  - 运行时读取：`BASE_PATH_TOOLKIT/utils/keys.json`（由 `sync_toolkit` `filter_keys` 白名单同步，文档中不硬编码明文密钥）
  - 源头维护：`BASE_PATH_CODING/routine/utils/keys.json`
- **认证方式**: URL Query 参数 `api_key=<FRED_API_KEY>`

## 核心端点

| 能力 | Method & Path | 核心参数 | 说明 |
|---|---|---|---|
| **拉取指标序列** | `GET /series/observations` | `series_id`, `file_type=json`, `observation_start`, `observation_end`, `limit`, `sort_order` | 拉取历史观测值（`sort_order=desc` + `limit=1` 取最新值） |
| **搜索指标 ID** | `GET /series/search` | `search_text`, `file_type=json`, `limit`, `order_by=popularity` | 按关键词搜 `series_id` 与单位/频率 |
| **查指标元数据** | `GET /series` | `series_id`, `file_type=json` | 查单位、频率、季节调整与最后更新时间 |
| **发布日历/清单** | `GET /releases` | `file_type=json`, `limit` | 查宏观数据发布源及日期 |

## 常用宏观序列 ID

| `series_id` | 含义 | 频率 |
|---|---|---|
| `DFF` | 有效联邦基金利率 (Effective Federal Funds Rate) | 日度 |
| `DGS10` / `DGS2` | 10 年期 / 2 年期美债收益率 | 日度 |
| `T10Y2Y` | 10Y–2Y 美债期限利差（倒挂监测） | 日度 |
| `CPIAUCSL` | 美国城市居民消费价格指数 (CPI, 季调) | 月度 |
| `PCEPI` / `PCEPILFE` | 个人消费支出价格指数 (PCE) / 核心 PCE | 月度 |
| `UNRATE` | 美国失业率 | 月度 |
| `M2SL` | 广义货币供应量 M2 (季调) | 月度 |
| `GDP` / `GDPC1` | 名义 GDP / 实际 GDP | 季度 |

## 注意事项
- **默认返回 XML**：所有请求**必须显式传 `file_type=json`**，否则返回 XML。
- **缺失值占位**：假期或非交易日观测值里的 `value` 可能为字符串 `"."`，数值转换前须过滤。

## 调用示例
```python
import json, os, urllib.parse, urllib.request

keys_path = os.path.join(BASE_PATH_TOOLKIT, "utils", "keys.json")
with open(keys_path, "r", encoding="utf-8") as f:
    api_key = json.load(f)["FRED_API_KEY"]

params = urllib.parse.urlencode({
    "series_id": "DFF",
    "limit": 5,
    "sort_order": "desc",
    "file_type": "json",
    "api_key": api_key,
})
req = urllib.request.Request(f"https://api.stlouisfed.org/fred/series/observations?{params}")
with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read().decode("utf-8"))
    print([(o["date"], o["value"]) for o in data["observations"] if o["value"] != "."])
```
