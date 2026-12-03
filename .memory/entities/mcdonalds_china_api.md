---
id: "mem-20261202-mcdc"
type: "entity"
env: "global"
confidence: "high"
tags: ["API", "mcdonalds", "麦当劳", "麦乐送", "点餐", "优惠券", "麦麦省", "积分", "营养成分", "活动日历", "数据源"]
---

# 麦当劳中国 API

查询中国大陆麦当劳门店、菜单价格、营养成分、活动日历、优惠券、积分账户或执行领券、算价与点餐时使用。

## 适用边界

- **适用地区**：仅限中国大陆地区（不含港澳台）。
- **操作确认红线**：只读查询与 `auto-bind-coupons`（用户明确要求一键领券时）可直接调用；涉及真实下单、取消订单、积分兑换/抽奖、创建收货地址或派对预约的写操作（`create-order`、`cancel-order`、`mall-create-order`、`draw-lottery`、`party-order-create`、`delivery-create-address`）**必须先经用户明确确认后再执行**。

## 基本信息
- **服务商**: 麦当劳中国（McDonald's China）
- **开放平台与文档**: https://open.mcd.cn/mcp / https://open.mcd.cn/mcp/doc
- **服务端点**: `https://mcp.mcd.cn`（根路径 `/`；不要拼接 `/mcp`）
- **协议**: MCP Streamable HTTP（直接发 JSON-RPC 2.0 `POST` 请求即可，无需启动 MCP 客户端；`Mcp-Session-Id` 非必需）
- **限流**: 每个 Token 每分钟最多 600 次请求（超限返回 HTTP 429，Token 失效返回 HTTP 401）

## 认证
- **API Key**: `{your_api_key}`（需在 https://open.mcd.cn/mcp 自行申领）
- **认证方式**: HTTP Header `Authorization: Bearer {api_key}`
- **连通性验证**: 调用 `tools/call` -> `now-time-info` 或 `query-my-account`（`arguments: {}`）
- 完整 Key 只写在私有记忆；对话、日志、skill、公开仓库里只允许掩码（如 `19SS…jgDW`）

## 调用方式
本地与云端化身均直接通过 HTTPS `POST` 调用 JSON-RPC 2.0 接口（云端沙盒出站需带 `Google-Agent` User-Agent 头）。

```text
POST https://mcp.mcd.cn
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

成功时 HTTP 200，响应在 `result.content[0].text` 中返回字段说明与完整 JSON 响应体。

## 工具分组（共 36 个）

| 场景 | 工具名 |
|---|---|
| 领券与活动 | `available-coupons`、`auto-bind-coupons`、`campaign-calendar`、`query-my-coupons`、`query-store-coupons`、`query-survey-coupon` |
| 门店与配送地址 | `query-nearby-stores`（`beType=1` 到店自提 / `5` 得来速）、`delivery-query-addresses`、`delivery-create-address`、`delivery-query-stores` |
| 菜单、算价与营养 | `query-meals`、`query-meal-detail`、`calculate-price`、`query-promotions`、`query-meal-assistance`、`list-nutrition-foods` |
| 点餐与订单 | `create-order`（`orderType=1` 到店 / `2` 外送）、`cancel-order`、`query-order`、`order-list` |
| 积分、商城与抽奖 | `query-my-account`、`query-mall-products`、`mall-gift-products`、`mall-product-detail`、`mall-create-order`、`mall-order-list`、`mall-order-detail`、`query-lottery-info`、`draw-lottery`、`query-my-prizes` |
| 主题派对与时间 | `query-party-city`、`query-party-store`、`query-party-store-date`、`query-party-store-session`、`party-order-create`、`now-time-info` |

## 常用业务要点

1. **到店自提 vs 麦乐送前置链路**：
   - 到店：先调 `query-nearby-stores` 拿到 `storeCode`（得来速 `beType=5` 需同步保留 `beCode`）→ `query-meals` / `query-store-coupons` → `calculate-price` → 确认后 `create-order`。
   - 外送：先调 `delivery-query-addresses` 拿到 `addressId` → `delivery-query-stores` 拿到可配送 `storeCode` → `query-meals` / `calculate-price` → 确认后 `create-order`。
2. **卡包券 vs 门店可用券**：`query-my-coupons` 仅展示资产不校验门店规则；下单前核验可用券应调用 `query-store-coupons`。
3. **营养配餐**：`list-nutrition-foods` 无参数，返回常见餐品的热量、蛋白质、脂肪、碳水、钠、钙数据，可与 `query-meals` 价格组合做热量/营养配餐。

## 示例

```python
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
        "name": "campaign-calendar",
        "arguments": {},
    },
}
resp = requests.post("https://mcp.mcd.cn", headers=headers, json=payload)
print(resp.json()["result"]["content"][0]["text"])
```
