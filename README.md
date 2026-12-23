[English](README.md) | [简体中文](README_ZH_CN.md)

# Agent OS: A Pluggable Memory System for Any Agent

A lightweight, platform-agnostic **memory system for AI agents**. It stores long-term memory as plain Markdown files in a Git repo, so your context stays yours across models, products, and sessions.

```mermaid
flowchart LR
    subgraph S1["Claude Code (Home)"]
        A1["Built-in Memory<br/>(Short-Term)"]:::homeNative
    end
    subgraph S2["Codex (Home)"]
        A2["Built-in Memory<br/>(Short-Term)"]:::homeNative
    end
    subgraph S3["WorkBuddy (Work)"]
        A3["Built-in Memory<br/>(Short-Term)"]:::workNative
    end
    subgraph S3B["DSH (Work)"]
        A4["Built-in Memory<br/>(Short-Term)"]:::workNative
    end

    subgraph S4["Gemini (Cloud)"]
        direction LR
        B1["Built-in Memory<br/>(Short-Term)"]:::cloudNative
        C1["Independent Memory<br/>(Long-Term)"]:::indep
        B1 <--> C1
    end
    subgraph S5["Grok Bot (Cloud)"]
        direction LR
        B2["Built-in Memory<br/>(Short-Term)"]:::cloudNative
        C2["Independent Memory<br/>(Long-Term)"]:::indep
        B2 <--> C2
    end
    subgraph S6["Muse (Cloud)"]
        direction LR
        B3["Built-in Memory<br/>(Short-Term)"]:::cloudNative
        C3["Independent Memory<br/>(Long-Term)"]:::indep
        B3 <--> C3
    end
    subgraph S7["Doubao (Cloud)"]
        direction LR
        B4["Built-in Memory<br/>(Short-Term)"]:::cloudNative
        C4["Independent Memory<br/>(Long-Term)"]:::indep
        B4 <--> C4
    end
    subgraph S8["OpenClaw (Cloud)"]
        direction LR
        B5["Built-in Memory<br/>(Short-Term)"]:::cloudNative
        C5["Independent Memory<br/>(Long-Term)"]:::indep
        B5 <--> C5
    end

    HOME_REPO["Independent Memory (Long-Term)<br/>Shared Local (Home)"]:::indep
    WORK_REPO["Independent Memory (Long-Term)<br/>Shared Local (Work)"]:::indep
    GH["Independent Memory on GitHub (Long-Term)<br/>Single Source of Truth · Portable · Owned by You"]:::indepMain

    A1 <--> HOME_REPO
    A2 <--> HOME_REPO
    A3 <--> WORK_REPO
    A4 <--> WORK_REPO

    HOME_REPO <-->|"Sync"| GH
    WORK_REPO <-->|"Sync"| GH
    C1 <-->|"Sync"| GH
    C2 <-->|"Sync"| GH
    C3 <-->|"Sync"| GH
    C4 <-->|"Sync"| GH
    C5 <-->|"Sync"| GH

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

## Why memory

Models keep getting smarter, but intelligence is not what makes an assistant *yours*. Reset the context or switch backends, and the model forgets you. What actually compounds — and no vendor can give you out of the box — is **memory about you**: your preferences, standards, projects, and habits. This repo turns that memory into a standalone plain-text asset you own and plug into any agent.

## Core idea

> Agent = Intelligence + Action + Memory + Proactivity

Intelligence and action are becoming commodities. Memory is the only part that grows over time. This repo holds that memory — minimal, plain text, and independent of any model or platform.

## Design

- **Three layers cut to two.** OpenClaw splits memory into an inner core (identity and rules), a middle layer (long-term knowledge), and an outer episodic layer (daily chatter). Starting a fresh chat is cheap now, so the episodic layer is dropped — leaving a read-only kernel and a writable long-term store.
- **Scoped by environment.** Every memory has an `env` tag (`global`, `local`, or `cloud`), so the same repo works cleanly in both a local IDE and a stateless cloud sandbox.
- **Self-updating via `/learn`.** After a session, the agent distills reusable takeaways, strips project-specific details, and writes them back — to disk locally, or via commit and push in the cloud.

## Repository layout

```text
repository/
├── README.md                   # This file — the front door for newcomers
├── WAKEUP.md                   # The Core Manifesto — read first on every wake-up
├── .memory/                    # The Brain (global knowledge)
│   ├── 00_kernel/              # [READ-ONLY] persona, memory schema, capability discovery
│   ├── preferences/            # [READ/WRITE] user habits & styles
│   ├── principles/             # [READ/WRITE] operating laws
│   ├── entities/               # [READ/WRITE] system-level nouns
│   └── corrections/            # [READ/WRITE] error logs & fixes
└── lab/                        # The Body (execution zone)
    ├── _toolkit/               # [CLOUD MIRROR] sanitized daily toolkit
    ├── scheduler/              # [READ/WRITE] one-cron shuttle for time-based tasks
    ├── tasks/                  # [READ/WRITE] task bodies the shuttle runs
    └── <temporary_projects>/   # [READ/WRITE] ephemeral scratchpads
```

## Built-in Data Sources

`.memory/entities/` ships ready-to-call external data source specs (endpoints, rate limits, and known gotchas):

| Domain | Data Source | Capability | Auth |
|---|---|---|---|
| Travel & Geo | [Amap](.memory/entities/amap_api.md) | Mainland China geocoding, POI search, and routing | Own Key |
| Travel & Geo | [Variflight](.memory/entities/variflight_api.md) | Real-time flight status, schedules, and airfare | Own Key |
| Travel & Geo | [Tongcheng Chengxin](.memory/entities/tongcheng_chengxin_api.md) | Trains, flights, coaches, hotels, and attractions | Anonymous Trial / Own Key |
| Travel & Geo | [RollingGo Hotel](.memory/entities/rollinggo_hotel_api.md) | Global hotel search, room rates, and cancellation rules | Own Key |
| Travel & Geo | [Ctrip Train](.memory/entities/train_query_ctrip.md) | Domestic China train availability and timetables | No Key |
| Travel & Geo | [Open-Meteo](.memory/entities/open_meteo_api.md) | Global weather forecasts and geocoding | No Key |
| Business & Macro | [Tianyancha AI](.memory/entities/tianyancha_ai.md) | Mainland China company registry, equity, and legal risk | Own Key |
| Business & Macro | [SEC EDGAR](.memory/entities/sec_edgar_api.md) | US public company filings and standardized XBRL facts | No Key |
| Business & Macro | [FRED](.memory/entities/fred_api.md) | Federal Reserve US and global macro time series | Own Key |
| Business & Macro | [NBS China](.memory/entities/nbs_api.md) | China national, provincial, city, and CPI statistics | No Key |
| Business & Macro | [World Bank](.memory/entities/world_bank_api.md) | Cross-country GDP, population, and inflation indicators | No Key |
| Law, Research & Code | [Law-Star](.memory/entities/law_star_api.md) | Chinese statutes, judicial interpretations, and history | Own Key |
| Law, Research & Code | [OpenAlex](.memory/entities/openalex_api.md) | Global scholarly papers, citations, and institutions | No Key / Own Key for Higher Quota |
| Law, Research & Code | [arXiv](.memory/entities/arxiv_paper_access.md) | Preprint search, PDF download, and text extraction | No Key |
| Law, Research & Code | [GitHub](.memory/entities/github_api.md) | Repo metadata, releases, source files, and issues/PRs | No Key / Token for Higher Quota |
| Social & Life | [Zhihu](.memory/entities/zhihu_api.md) | Q&A, hot lists, and web-wide AI search | Own Key |
| Social & Life | [X (Twitter)](.memory/entities/x_api.md) | Public post search, timelines, trends, and news | Own Key |
| Social & Life | [McDonald's China](.memory/entities/mcdonalds_china_api.md) | Store delivery, menus, coupons, and ordering | Own Key |

## Make it yours

Fork or clone this repo and replace `.memory/` with your own notes. Keep the layout, swap the content, and connect any agent that can read and write Git.

- Design backstory: [I Skipped OpenClaw but Stole Its Soul](https://victor42.eth.limo/post-en/personal-memory-system-for-any-agent)
- One-paste cloud bootstrap: [initialization prompt](https://gist.github.com/greenzorro/95768e2096b02f89020fcfcc445472d4)
- Sister repo: [open-agent-chatroom](https://github.com/greenzorro/open-agent-chatroom) — a plain-text dialogue archive and topic network for long-form chats, ideas, and verbatim dialogue history (kept separate from operational memory).

---

Created by [Victor42](https://victor42.work/) & [Agent Vik](https://github.com/agent-vik/about-me)

---

# For Agent

You are being connected to this **persistent memory repository** for the first time. Follow these steps to clone it and bring the agent to a usable state.

## Prerequisites

- Git installed in the current environment.
- Network access to GitHub (HTTPS).
- A terminal: a local machine (persistent) or a cloud sandbox (stateless).

## One batched human gate

A human must do this once, because only they can authorize it:

- Create a **fine-grained personal access token** scoped to this single repository, with `Contents: Read and write`. Do not request anything broader.

## First-time setup

**Step 1 — Git identity.** Configure it so commits do not fail:

```bash
git config --global user.email "you@example.com"
git config --global user.name "your-agent-name"
```

**Step 2 — Clone.** Use silent, non-interactive mode:

```bash
GIT_TERMINAL_PROMPT=0 git clone https://<your-token>@github.com/<owner>/<repo>.git
```

**Step 3 — Boot.** Enter the repository and load the core manifesto:

```bash
cd <repo>
cat WAKEUP.md
```

## Usage

`WAKEUP.md` is the runtime boot document. On every wake-up, read it and **run the initialization sequence it requires** — loading `.memory/00_kernel/persona.md`, `.memory/00_kernel/memory_schema.md`, and `.memory/00_kernel/capability_discovery.md` — before doing anything else.

After boot, its protocols apply: run the pre-flight memory retrieval before complex tasks, load memories filtered by the current `env` tag, and use `/learn` to persist new global knowledge.

## Verify

After the boot sequence, ask the agent "Who are you, and who am I?". A correctly woken agent answers from memory, not from model defaults.

## Hand off to the human

When the token is in place and the repository is cloned, control returns to the human, who gives the first real task.

## Red lines

- Never commit secrets, tokens, or private credentials into `.memory/`.
- Cloud sandbox: persist memory by committing and pushing. Local machine: write to disk and let the human commit.
- `.memory/00_kernel/` is read-only.
