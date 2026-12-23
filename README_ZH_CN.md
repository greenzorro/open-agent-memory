[English](README.md) | [简体中文](README_ZH_CN.md)

# Agent OS：可插拔的 Agent 记忆系统

这是一套轻量、不限平台的 **AI Agent 记忆系统**，用 Git 仓库里的纯 Markdown 文件存长期记忆，不随单个模型、产品或会话失效。

```mermaid
flowchart LR
    subgraph S1["Claude Code（家）"]
        A1["自带记忆（短期）"]:::homeNative
    end
    subgraph S2["Codex（家）"]
        A2["自带记忆（短期）"]:::homeNative
    end
    subgraph S3["WorkBuddy（公司）"]
        A3["自带记忆（短期）"]:::workNative
    end
    subgraph S3B["DSH（公司）"]
        A4["自带记忆（短期）"]:::workNative
    end

    subgraph S4["Gemini（云端）"]
        direction LR
        B1["自带记忆（短期）"]:::cloudNative
        C1["独立记忆（长期）"]:::indep
        B1 <--> C1
    end
    subgraph S5["Grok Bot（云端）"]
        direction LR
        B2["自带记忆（短期）"]:::cloudNative
        C2["独立记忆（长期）"]:::indep
        B2 <--> C2
    end
    subgraph S6["Muse（云端）"]
        direction LR
        B3["自带记忆（短期）"]:::cloudNative
        C3["独立记忆（长期）"]:::indep
        B3 <--> C3
    end
    subgraph S7["豆包（云端）"]
        direction LR
        B4["自带记忆（短期）"]:::cloudNative
        C4["独立记忆（长期）"]:::indep
        B4 <--> C4
    end
    subgraph S8["OpenClaw（云端）"]
        direction LR
        B5["自带记忆（短期）"]:::cloudNative
        C5["独立记忆（长期）"]:::indep
        B5 <--> C5
    end

    HOME_REPO["独立记忆（长期）<br/>本地共享（家）"]:::indep
    WORK_REPO["独立记忆（长期）<br/>本地共享（公司）"]:::indep
    GH["GitHub 独立记忆（长期）<br/>唯一真相源，随意迁移，数据主权归你"]:::indepMain

    A1 <--> HOME_REPO
    A2 <--> HOME_REPO
    A3 <--> WORK_REPO
    A4 <--> WORK_REPO

    HOME_REPO <-->|"同步"| GH
    WORK_REPO <-->|"同步"| GH
    C1 <-->|"同步"| GH
    C2 <-->|"同步"| GH
    C3 <-->|"同步"| GH
    C4 <-->|"同步"| GH
    C5 <-->|"同步"| GH

    classDef homeNative fill:#ffffff,stroke:#059669,color:#064e3b,stroke-width:1.4px;
    classDef workNative fill:#ffffff,stroke:#4f46e5,color:#1e1b4b,stroke-width:1.4px;
    classDef cloudNative fill:#ffffff,stroke:#ea580c,color:#431407,stroke-width:1.4px;
    classDef indep fill:#fef3c7,stroke:#d97706,color:#451a03,stroke-width:1.6px;
    classDef indepMain fill:#fef3c7,stroke:#d97706,color:#451a03,stroke-width:2.6px;

    style S1 fill:#ecfdf5,stroke:#10b981,color:#064e3b
    style S2 fill:#ecfdf5,stroke:#10b981,color:#064e3b
    style S3 fill:#eef2ff,stroke:#6366f1,color:#1e1b4b
    style S3B fill:#eef2ff,stroke:#6366f1,color:#1e1b4b
    style S4 fill:#fff7ed,stroke:#f97316,color:#431407
    style S5 fill:#fff7ed,stroke:#f97316,color:#431407
    style S6 fill:#fff7ed,stroke:#f97316,color:#431407
    style S7 fill:#fff7ed,stroke:#f97316,color:#431407
    style S8 fill:#fff7ed,stroke:#f97316,color:#431407
```

## 为什么是“记忆”

模型越来越聪明，但真正让助手成为“你的”助手的，不是智商，而是它记住的关于你的事——你的偏好、标准、项目和做事习惯。上下文一清空、产品一换后端，模型就会忘掉这些。这个项目把这份记忆抽成一份独立资产：由你保存，随时插进下一个 Agent。

## 核心公式

> Agent = 智能 + 行动能力 + 记忆 + 主动性

智能和行动能力正在趋同，只有记忆会越用越多。这个仓库只存这一项：极简、纯文本，不绑定任何模型或平台。

## 设计要点

- **三层砍成两层**：OpenClaw 的记忆分内层（身份与规则）、中层（长期知识）、表层（日常琐事）。现在新开对话成本很低，表层直接砍掉，只留只读内核和可写长期记忆。
- **按环境隔离**：每条记忆都带 `env` 标签（`global`、`local`、`cloud`），同一份仓库既能跑本地 IDE，也能跑无状态云端沙盒。
- **用 `/learn` 自进化**：Agent 把一次对话里的收获去掉项目细节，写回全局记忆——本地直接落盘，云端则提交并推送。

## 仓库结构

```text
仓库/
├── README.md                   # 本文件——面向新人的门面
├── WAKEUP.md                   # 核心宣言——每次唤醒先读
├── .memory/                    # 大脑（全局知识）
│   ├── 00_kernel/              # [只读] 角色设定、记忆格式、能力发现
│   ├── preferences/            # [读/写] 用户偏好与风格
│   ├── principles/             # [读/写] 行动准则
│   ├── entities/               # [读/写] 系统级概念
│   └── corrections/            # [读/写] 错误日志与修复
└── lab/                        # 身体（行动空间）
    ├── _toolkit/               # [云端镜像] 脱敏后的日常工具
    ├── scheduler/              # [读/写] 单 cron 班车，按时段跑任务
    ├── tasks/                  # [读/写] 班车执行的任务正本
    └── <temporary_projects>/   # [读/写] 临时项目目录
```

## 内置数据源

`.memory/entities/` 内已沉淀可直接调用的外部数据源文档（含接口参数、限流与踩坑记录）：

| 领域 | 数据源 | 能力 | 鉴权 |
|---|---|---|---|
| 出行与地理 | [高德地图](.memory/entities/amap_api.md) | 中国大陆地理编码、POI 搜索与路线规划 | 自备 Key |
| 出行与地理 | [飞常准](.memory/entities/variflight_api.md) | 实时航班动态、起降时刻与机票价格 | 自备 Key |
| 出行与地理 | [同程程心](.memory/entities/tongcheng_chengxin_api.md) | 火车票、机票、长途汽车、酒店与景区信息 | 匿名试用 / 自备 Key |
| 出行与地理 | [RollingGo 酒店](.memory/entities/rollinggo_hotel_api.md) | 全球酒店实时检索、房型报价与退改政策 | 自备 Key |
| 出行与地理 | [携程火车票](.memory/entities/train_query_ctrip.md) | 国内车次余票与时刻查询 | 免 Key |
| 出行与地理 | [Open-Meteo](.memory/entities/open_meteo_api.md) | 全球天气预报与地理编码 | 免 Key |
| 商业与宏观 | [天眼 AI（天眼查）](.memory/entities/tianyancha_ai.md) | 中国大陆企业工商、股权与司法风险 | 自备 Key |
| 商业与宏观 | [SEC EDGAR](.memory/entities/sec_edgar_api.md) | 美股公司财报申报与标准化 XBRL 财务数据 | 免 Key |
| 商业与宏观 | [FRED](.memory/entities/fred_api.md) | 美联储美国及全球宏观经济时间序列 | 自备 Key |
| 商业与宏观 | [国家统计局](.memory/entities/nbs_api.md) | 中国宏观、分省、城市与物价统计指标 | 免 Key |
| 商业与宏观 | [世界银行](.memory/entities/world_bank_api.md) | 跨国 GDP、人口与通胀等公开发展指标 | 免 Key |
| 法规、学术与代码 | [法律之星](.memory/entities/law_star_api.md) | 中国法律法规、司法解释与历史版本核验 | 自备 Key |
| 法规、学术与代码 | [OpenAlex](.memory/entities/openalex_api.md) | 全球学术论文、引用关系与作者机构检索 | 免 Key / 自备 Key 提额 |
| 法规、学术与代码 | [arXiv](.memory/entities/arxiv_paper_access.md) | 预印本论文检索、PDF 下载与正文解析 | 免 Key |
| 法规、学术与代码 | [GitHub](.memory/entities/github_api.md) | 开源仓库元数据、Release、源码与 Issue/PR | 免 Key / Token 提额 |
| 社交与生活 | [知乎](.memory/entities/zhihu_api.md) | 站内问答、热榜与全网 AI 搜索 | 自备 Key |
| 社交与生活 | [X (Twitter)](.memory/entities/x_api.md) | 公开推文检索、时间线、趋势与新闻 | 自备 Key |
| 社交与生活 | [麦当劳中国](.memory/entities/mcdonalds_china_api.md) | 门店配送、菜单定价、优惠券与点餐 | 自备 Key |

## 让它变成你的

Fork 或 clone 这个仓库，把 `.memory/` 换成你自己的内容。目录结构不变，内容换成你的，就能接给任何能读写 Git 仓库的 Agent。

- 设计来龙去脉：[《我没玩 Openclaw，但把它的魂学来了》](https://victor42.eth.limo/post/personal-memory-system-for-any-agent)
- 云端一键引导：[初始化指令](https://gist.github.com/greenzorro/95768e2096b02f89020fcfcc445472d4)
- 姊妹项目：[open-agent-chatroom](https://github.com/greenzorro/open-agent-chatroom) — 专门存放长聊、随想与推导原话的纯文本对话存档与主题索引库（与记忆系统的行动规则分开维护）。

---

Created by [Victor42](https://victor42.work/) & [Agent Vik](https://github.com/agent-vik/about-me)
