# TalosBrain · 个人第二外脑（v1 基础开源包）

> **外脑玩家 / Haaper 星链实验室 · 第一枪（TALOS 个人数据底座开源版）**  
> 让普通人、知识工作者和开发者在 **10 分钟内** 搭出属于自己的本地个人数据底座，不再在不同 AI 聊天框之间反复复制粘贴上下文。

- **星链实验室门户**：https://hanhan758.github.io/haaper-starlink-portal/
- **开源协议**：MIT License
- **当前版本**：`v1.0.0`（基础开源包：空白库初始化 + 核心目录规范 + 跨 AI 基础工作流 + 一键初始化脚本）

---

## 什么是「分步解锁式开源」？

为了确保每一次开源都建立在真实用户反馈之上，而不是扔出一堆没人跑通的代码，TalosBrain 采用 **社区实测闯关解锁**：

| 阶段 | 解锁条件 | 开放内容 |
|---|---|---|
| **当前开放（v1 基础包）** | 立即可用 | 空白 Obsidian 外脑模板、4+1 目录规范、`START-HERE.md` 10 分钟上手指南、跨 AI 通用协作协议与提示词、零依赖初始化/校验脚本 |
| **第 1 关解锁** | 累计 **20 份** 真机实测打卡（`starlink:unlock`） | 高阶自动化插件 + 跨宿主 Skill 套件全开源 |
| **第 2 关解锁** | 累计 **50 位** 贡献者上墙 | 多库协同与自定义领域工作流模板 |

---

## 10 分钟极速上手

不需要会写代码，也不强依赖特定付费工具。详细图文步骤请直接阅读 **[START-HERE.md](START-HERE.md)**：

1. **获取基础包**：点击本页右上角绿色按钮 `Code` → `Download ZIP` 解压（或 `git clone https://github.com/Hanhan758/talosbrain.git`）。
2. **初始化外脑库**（二选一）：
   - **纯小白零命令**：直接把 `vault-template/` 文件夹复制到你想存放知识的位置（如桌面或文档目录），改名为 `MyBrain`，用 [Obsidian](https://obsidian.md/) 选择「打开文件夹作为仓库」即可。
   - **命令行一键建库**（macOS / Windows 通用，需 Python 3）：
     ```bash
     python3 scripts/init_brain.py --target ~/MyBrain
     ```
3. **接入你常用的 AI 工具**：
   - 使用 **Claude Code / Codex / Cursor / Antigravity**：将 `workflows/AGENTS.md` 留在你的外脑根目录（`init_brain.py` 会自动复制），直接在目录内对话即可。
   - 使用 **豆包 / DeepSeek / ChatGPT 等网页 AI**：直接复制 `workflows/PROMPTS.md` 中的提示词，把你的碎片想法转成标准笔记存进 `00-收件箱/`。
4. **提交实测打卡，推进解锁进度 +1**：
   - 前往本仓库 [Issues → 新建 Issue](https://github.com/Hanhan758/talosbrain/issues/new/choose)，选择 **「🚀 TalosBrain v1 实测打卡（解锁 +1）」** 提交你的体验或卡点；
   - 核验通过并打上 `starlink:unlock` 标签后，星链门户的开源解锁条会自动 +1，你也将永久登上 **三轨贡献墙**。

---

## 目录结构

```text
talosbrain/
├── README.md                     # 本说明文档
├── START-HERE.md                 # 10 分钟小白搭脑 4 步通关指南
├── LICENSE                       # MIT 开源协议
├── vault-template/               # 可直接用 Obsidian 打开的空白第二大脑模板
│   ├── DIRECTORY-SPEC.md         # 4+1 目录规范与命名约定
│   ├── 00-收件箱/                # 所有灵光一闪与未整理碎片的唯一入口
│   ├── 01-项目/                  # 有明确目标和截止期的进行中事务
│   ├── 02-领域与知识/            # 长期沉淀的领域资料与方法论
│   ├── 03-复盘与洞察/            # 周复盘、月复盘与跨项目洞察
│   └── 99-模板/                  # 笔记、项目卡与复盘标准模板
├── workflows/
│   ├── AGENTS.md                 # 面向 Claude Code / Codex / Cursor 的通用协作协议
│   └── PROMPTS.md                # 面向豆包 / 通用网页 AI 的 3 组高频提示词
├── scripts/
│   ├── init_brain.py             # 零依赖 Python 3 一键建库脚本
│   ├── validate_brain.py         # 模板与个人外脑目录健康检查脚本
│   ├── tidy.py                   # 收件箱按 frontmatter 自动落位（日常维护）
│   └── check-frontmatter.py      # 库结构校验：四字段 / 日期格式 / 命名
└── .github/ISSUE_TEMPLATE/       # 星链实测打卡与三轨贡献表单模板
```

---

## 建库之后：三条维护命令

建库只是第一步，库能不能活下来取决于「每周 10 分钟归位」。三个零依赖脚本（在**你的外脑库根目录**运行）：

```bash
# 1. 跑完建库/改完笔记，检查结构是否合规（四字段 / created 格式 / 文件名）
python scripts/check-frontmatter.py

# 2. 收件箱堆积了，先看归档计划（不动文件）
python scripts/tidy.py
#    确认没问题再执行
python scripts/tidy.py --apply

# 3. 仓库/模板自身的健康检查
python scripts/validate_brain.py
```

`tidy.py` 的归档规则（读笔记 frontmatter 的 `tags`）：

| tags 命中 | 归档到 |
|---|---|
| 复盘 / 周复盘 / 月复盘 / 总结 / review / 洞察 | `03-复盘与洞察/` |
| 项目 / project / 进行中 / doing | `01-项目/` |
| 知识 / 规范 / 索引 / 手册 / 方法论 / knowledge | `02-领域与知识/` |
| 其余（`status: inbox` 且无归属线索） | 留在 `00-收件箱/`，等你手动判断 |

两个脚本都支持 `--brain <路径>` 指定库位置，Windows / macOS / Linux 通用，不依赖任何第三方包。

> 实测参考：已有 Obsidian 的用户，从下载到跑通闭环约 **10 分钟**；全新机器（含下载安装 Obsidian）约 **25 分钟**。

---

## 参与共建（三轨贡献墙）

不管你现在处于什么阶段，完成 **1 次有效实测、笔记或 PR** 即可登上 [Haaper 星链实验室贡献墙](https://hanhan758.github.io/haaper-starlink-portal/)：

- **质量守门员（`starlink:guardian`）**：在 macOS / Windows 跑通建库并提交真实体验、截图或卡点报告；
- **共建传播者（`starlink:evangelist`）**：补充新手 FAQ、写一篇 500 字搭脑实战复盘或优化 `START-HERE.md`；
- **核心构建者（`starlink:builder`）**：优化初始化脚本、新增实用模板或提交跨 AI 工作流改进 PR。
