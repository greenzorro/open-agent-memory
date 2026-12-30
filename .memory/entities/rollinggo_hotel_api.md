---
id: "mem-20261201-rgho"
type: "entity"
env: "global"
confidence: "high"
tags: ["API", "rollinggo", "酒店", "海外酒店", "国内酒店", "房型", "房价", "退改政策", "旅游", "数据源"]
---

# RollingGo 酒店 API

查询全球酒店列表、实时房型报价、含早情况、取消政策与静态设施详情时使用。

## 适用边界

- **海内外通用**：擅长**海外/境外酒店查询**（日本、东南亚、欧美等国际目的地库存与价格优势显著）；**中国大陆国内覆盖也较全面，具备日常可用性**（县城及景区周边主流酒店、连锁与大量民宿均有实时报价，常规选店够用）。
- **国内兜底条件**：
  - 若需**穷尽所有可选房源**，或需查看**开业/装修时间、精确床宽（米/厘米）、用户评分、评价数与差评率**，以携程 `hotel-comparer` 浏览器插件为准——RollingGo 均不返回这些维度；
  - 区域搜索（`searchHotels`）默认过滤无报价酒店，部分国内特色精品民宿在 B2B 通道无实时库存时不会出现在列表里，可按酒店名（`placeType: "hotel"`）定向核验档案；
  - 区域搜索排序与国内习惯不完全一致，必要时需翻完 `nextPageToken` 全页再筛选。

## 基本信息
- **服务商**: RollingGo（深圳市道旅科技有限公司 / DidaTravel 旗下 AI 旅行分销平台）
- **官网与文档**: https://rollinggo.store / https://github.com/RollingGo-AI/RollingGo-hotel-MCP-CN
- **服务端点**: `https://mcp.rollinggo.ai/mcp`
- **协议**: MCP Streamable HTTP（直接发 JSON-RPC 2.0 `POST` 请求即可，无需启动 MCP 客户端；`Mcp-Session-Id` 非必需）

## 认证
- **API Key**: `{your_api_key}`（需按官方文档指引自行申领）
- **认证方式**: HTTP Header `Authorization: Bearer {api_key}`
- **连通性验证**: 调用 `tools/list` 或 `tools/call` -> `getHotelSearchTags`（`arguments: {}`）
- 完整 Key 只写在私有记忆；对话、日志、skill、公开仓库里只允许掩码（如 `mcp_1475…164e`）

## 调用方式
本地与云端化身均直接通过 HTTPS `POST` 调用 JSON-RPC 2.0 接口（云端沙盒出站需带 `Google-Agent` User-Agent 头）。

```text
POST https://mcp.rollinggo.ai/mcp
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

成功时 HTTP 200，响应为 `{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"<JSON字符串>"}]}}`，解析 `result.content[0].text` 即可得到业务 JSON。

## 工具清单

| 工具名 | 作用 | 必填参数 | 常用可选参数 |
|---|---|---|---|
| `searchHotels` | 按目的地、日期、星级、预算等初筛全球酒店候选与最低参考价 | `originQuery`, `place`, `placeType` | `checkInParam` (`checkInDate`, `stayNights`, `adultCount`), `filterOptions` (`starRatings`, `distanceInMeter`), `hotelTags` (`maxPricePerNight`, `preferredBrands`, `requiredTags`), `localeParam` (`currency`, `language`), `size` (默认 5, 最大 10), `nextPageToken` |
| `getHotelDetail` | 查询单家酒店实时房型、含税价、库存、含早与取消政策 | `hotelId` 或 `name`（优先传 `hotelId`） | `dateParam` (`checkInDate`, `checkOutDate`), `occupancyParam` (`adultCount`, `childCount`, `childAgeDetails`, `roomCount`), `filter` (`cancelPolicy`: `CANCELABLE`/`NON_CANCELABLE`, `mealType`: `WITH_BREAKFAST`/`SINGLE_BREAKFAST`/`DOUBLE_BREAKFAST`/`NO_MEAL`, `matchMode`: `ALL`/`ANY`), `localeParam` |
| `getHotelStaticInfo` | 获取酒店静态介绍（不含实时房价/库存，无需日期） | `hotelId` 或 `name` | `categories` (`basic`, `location`, `policy`, `facilities`, `images`, `tags`), `localeParam` (`language`: `ZH`/`JA`/`EN`) |
| `getHotelSearchTags` | 获取当前可用的酒店筛选标签元数据 | 无 | — |

## 返回字段边界

- **`getHotelDetail`（房型级）**：返回 `roomName`、`averagePrice`、`bedTypeDescription`（仅床型与数量如 `"1 大床"` / `"2 单人床"`，无床宽尺寸）、`mealAmount` / `mealTypeStr`、`cancelPolicy`、`cancelable`，以及 `roomInfo`（`hasWindow` 布尔值、`size` 面积、`maxOccupancy`、`hasWifi`、`images`）；**不含**房型级禁烟字段。
- **`getHotelStaticInfo`（酒店级）**：返回简介、地址/经纬度、入住退房时间、儿童加床政策、`facilities`（含酒店级 `"无烟楼层"` / `"公共区域禁烟"` / `"吸烟区"`）；**不含**开业时间、装修时间、用户评分、评价总数及差评数据。

## 使用要点

1. **`place` 与 `placeType` 匹配**：`placeType` 可选 `city`, `airport`, `point_of_interest`, `train_station`, `subway_station`, `hotel`, `district/county`, `detailed address`。搜城市建议带国家/省名，搜地标/区域建议带城市名。
2. **两段式查价**：先用 `searchHotels` 筛出候选并拿到 `hotelId`（及 `bookingUrl`、`price.lowestPrice`），再用 `getHotelDetail` 查指定酒店的分房型实时报价、含早与免费取消规则。
3. **带娃出行参数**：`getHotelDetail` 的 `occupancyParam` 原生支持 `childCount` 与 `childAgeDetails`（如 `[4]`），与 `adultCount` 配合可准确查询亲子入住的房型与加床政策。
4. **币种与语言**：`localeParam` 支持 `currency`（默认 `CNY`，支持 `JPY`、`USD`、`EUR` 等 25 种）与 `language`（`ZH` / `JA` / `EN`）。

## 示例

```python
import json
import requests

headers = {
    "Authorization": "Bearer {your_api_key}",  # 见「认证」章节
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
}
payload = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
        "name": "searchHotels",
        "arguments": {
            "originQuery": "Tokyo 4-star hotels on 2026-12-20",
            "place": "Tokyo Japan",
            "placeType": "city",
            "checkInParam": {"checkInDate": "2026-12-20", "stayNights": 1, "adultCount": 2},
            "filterOptions": {"starRatings": [4.0, 4.5]},
            "localeParam": {"currency": "CNY", "language": "ZH"},
            "size": 5,
        },
    },
}
resp = requests.post("https://mcp.rollinggo.ai/mcp", headers=headers, json=payload)
data = json.loads(resp.json()["result"]["content"][0]["text"])
```
