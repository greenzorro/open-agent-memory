---
id: "mem-20261127-sec-edgar"
type: "entity"
env: "global"
confidence: "high"
tags: ["API", "SEC", "EDGAR", "美股", "财报", "10-K", "10-Q", "13F", "XBRL", "投资", "数据源"]
---

# SEC EDGAR API

## 基本信息
- **服务商**: U.S. Securities and Exchange Commission (SEC)
- **覆盖范围**: 美国上市公司一手监管披露文件（10-K 年报、10-Q 季报、8-K 重大事项）、机构持仓（13F）及结构化 XBRL 财务事实数据
- **文档**: https://www.sec.gov/edgar/sec-api-documentation
- **认证**: 免 API Key，免费永久开放

## 强制请求规范
- **必须携带自定义 `User-Agent`**：格式为 `AppName contact@domain`，缺省或通用浏览器 UA 会直接返回 `HTTP 403`。示例：`User-Agent: YourAppName contact@example.com`
- **频率限制**: 最高 **10 次/秒**；批量拉取时控制请求间隔，避免并发刷表。

## 核心端点

| 能力 | Method & URL | 说明 |
|---|---|---|
| **Ticker ↔ CIK 映射** | `GET https://www.sec.gov/files/company_tickers.json` | 全量美股股票代码与 `cik_str` 映射表；请求时须把 CIK 左侧补零至 **10 位**（如 `0000320193`） |
| **申报文件清单** | `GET https://data.sec.gov/submissions/CIK{cik10}.json` | 返回公司实体信息及最新/历史 filings（`accessionNumber`、`form`、`filingDate`、`primaryDocument`） |
| **结构化财务事实（XBRL）** | `GET https://data.sec.gov/api/xbrl/companyfacts/CIK{cik10}.json` | 直接返回 US-GAAP / DEI 全历史标准化财务指标时间序列（营收、净利润、现金流、在外股本等），无需手解析 HTML 财报 |

- **原文访问格式**：由 `submissions` 拿到的 `accessionNumber` 去掉连字符 `-`，拼为 `https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession_no_dash}/{primaryDocument}`。

## 调用示例
```python
import json, urllib.request

HEADERS = {"User-Agent": "YourAppName contact@example.com"}

# 1. 查 Apple (CIK 0000320193) 最新申报清单
req = urllib.request.Request(
    "https://data.sec.gov/submissions/CIK0000320193.json",
    headers=HEADERS,
)
with urllib.request.urlopen(req, timeout=15) as resp:
    data = json.loads(resp.read().decode("utf-8"))
    recent = data["filings"]["recent"]
    print(recent["form"][:5], recent["filingDate"][:5])
```
