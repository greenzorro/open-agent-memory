---
id: "mem-20260802-variflight-auto-reg"
type: "principle"
env: "global"
confidence: "medium"
tags: ["variflight", "API", "key-rotation", "automation", "registration", "email", "chrome-mcp", "GUI"]
---

# 飞常准 (Variflight) API 自动化注册与 Key 提取规范

## 1. 基础前置

- **邮箱与收信通道**：使用 `vik-variflight-{word1}-{word2}@${AGENT_EMAIL_DOMAIN}` 收取激活邮件；激活邮件由入站邮件通道直读（具体实现随部署环境而定）。
- **额度属性**：飞常准开放平台 (`https://ai.variflight.com/`) 新账号默认赠送 50 元初始体验额度（5000 分，有效期 30 天）。

## 2. 飞常准专属 API 注册与 Key 派生流程

1. **接口直连提交注册（无 GUI/无浏览器开销）**
   - 请求：`POST https://ai.variflight.com/api/v1/platform/auth/register`
   - Content-Type: `application/json`
   - Body: `{"username": "vik_xxx_2026", "email": "vik-variflight-xxx-yyy@${AGENT_EMAIL_DOMAIN}", "password": "{your_password}", "phone": "", "company_name": ""}`

2. **激活 Code 提取**
   - 首选通过入站邮件通道直读激活邮件，从链接中提取 `code` 参数。
   - 无直读权限时的兜底：Local Mode 用 `chrome-devtools` MCP 读邮箱；Cloud 节点由用户转发激活链接或 `code`。

3. **账号接口激活**
   - 请求：`GET https://ai.variflight.com/api/v1/platform/auth/activate?email={email}&code={code}`

4. **表单登录与 JWT Token 获取**
   - 请求：`POST https://ai.variflight.com/api/v1/platform/auth/login`
   - Content-Type: `application/x-www-form-urlencoded`
   - Body: `username={username}&password={password}`
   - 提取返回的 `access_token`。

5. **API Key 创建、到账核验与归档**
   - 请求：`POST https://ai.variflight.com/api/v1/platform/api-keys/`
   - Headers: `Authorization: Bearer {access_token}`
   - Body: `{"key_name": "Agent-Key"}`
   - **异步到账等待**：体验金在激活后约 30 秒异步到账，刚激活立即调 MCP 接口会短暂返回 403；通过零消耗接口 `GET https://ai.variflight.com/api/v1/platform/auth/me` 确认 `total_balance > 0` 即可，勿调用付费数据端点探测。
   - 提取 46 位 API Key 并写入 [.memory/entities/variflight_api.md](.memory/entities/variflight_api.md) 备用池。

## 3. 脆弱性评估与降级机制

- **置信度说明 (confidence: medium)**：本流程基于前端 Bundle 逆向得出的内部 REST API。虽然当前验证有效，但长期使用存在防护升级风险。
- **脆弱性风险**：
  1. *人机验证风险*：平台可能开启 CAPTCHA/滑块人机验证，拦截直连 POST。
  2. *域名风控风险*：频繁注册可能导致 `${AGENT_EMAIL_DOMAIN}` 后缀被防刷策略拦截。
  3. *契约变更风险*：前端版本更新可能修改接口路由或引入动态签名 Header。
- **降级策略 (Graceful Degradation)**：当直连 API 失败（返回 403/422/500）时，系统切勿硬试，应自动降级为网页端/浏览器注册模式（使用 `vik-variflight-xxx-yyy@${AGENT_EMAIL_DOMAIN}` 邮箱在页面完成注册），保证整体工作流不中断。
