# 实证工作专家

一个面向现实实证项目交付的执行型工作流，而不只是方法清单。

现实中，尤其是在面向《经济研究》等高标准期刊投稿时，作者通常需要提交可复现代码、结果说明和配套文档，而这些材料往往对代码结构、路径管理、模块注释、日志记录和结果导出都有较高的规范要求。本仓库希望解决的，不只是“把结果跑出来”，而是进一步帮助你把项目整理成更接近正式复现材料的状态。

更具体地说，这个项目希望帮助你先选好并下载自己认可的高质量可复现代码或权威论文复现文档，在此基础上模仿其成熟的代码风格、注释方式、模块划分、日志习惯和输出规范，再进一步组织并生成你自己的优秀项目文件。换句话说，我们强调的不是机械复制，而是以高质量复现文档为参照，把你自己的实证项目写得更规范、更清晰、更容易审查，也更容易复跑。

同时需要说明的是：**本仓库不是对上游方法库的替代品，而是建立在上游能力底座之上的执行工作流。** 如果你希望充分使用这套体系，建议先下载并补充上游仓库 [Awesome-Agent-Skills-for-Empirical-Research](https://github.com/brycewang-stanford/Awesome-Agent-Skills-for-Empirical-Research)，把它作为研究方法、任务手册和论文全流程支持的基础，再结合本仓库完成日常项目执行。

本仓库的目标，是把“会做研究”进一步落到“能把项目规范地做完”。它强调项目隔离、脚本规范、日志留痕、表图输出和复现证据链，让智能体不只是给建议，而是真正按项目制完成数据清洗、变量构造、回归执行和结果交付。

## 这个仓库为什么存在

上游仓库 [Awesome-Agent-Skills-for-Empirical-Research](https://github.com/brycewang-stanford/Awesome-Agent-Skills-for-Empirical-Research) 的贡献非常重要。它覆盖了论文全流程的广泛技能库，包括选题、文献综述、实证分析、论文写作、修改润色、复现和审稿回复等环节，为研究型智能体提供了很强的方法基础。

但真实研究工作里，很多问题并不在“知不知道方法”，而在“能不能把一个项目按规范做出来”。

所以，本仓库不是要替代上游仓库，而是在其基础上补上一层更偏执行的工作流外壳：

- 更严格的项目边界
- 更明确的咨询 / 执行分流
- 更标准化的 Stata 运行路径
- 更完整的日志、表格、图形和 manifest 证据链

```mermaid
flowchart LR
    A["上游仓库<br/>全流程研究技能与方法库"] --> B["本仓库<br/>面向项目执行的工作流规范"]
    B --> C["项目隔离"]
    B --> D["脚本与日志标准化"]
    B --> E["表图与产出治理"]
    B --> F["复现证据链"]
```

## 与上游仓库的区别

| 维度 | Awesome-Agent-Skills-for-Empirical-Research | 实证工作专家 |
| --- | --- | --- |
| 主要定位 | 全流程研究技能库 | 实证项目执行工作台 |
| 默认重心 | 论文生命周期全覆盖 | 默认聚焦“项目执行” |
| 工作方式 | 方法导向、覆盖面广 | 规则导向、强调交付 |
| 典型产出 | 方法说明、技能参考、研究建议 | 干净的项目目录、`.do`、日志、表图、导出数据、manifest |
| 项目治理 | 相对灵活 | 强约束的项目隔离与路径规范 |
| 复现导向 | 提供参考与技能 | 把复现要求嵌入日常执行流程 |

## 我们做了哪些优化和补充

### 1. 从“方法库”进一步推进到“执行系统”

上游仓库擅长告诉你“有哪些方法、什么场景可用、如何理解策略”。本仓库进一步回答的是：

- 项目应该放在哪里
- 数据应该怎样分层存放
- `.do` 文件该如何组织
- Stata 应该如何统一运行
- 日志、表格、图形和导出数据怎样留痕

也就是说，我们补上的不是“更多方法”，而是“把方法稳定落地为项目执行”的那一层。

### 2. 更强调现实投稿中的代码规范

现实投稿中，尤其是面向《经济研究》等高标准期刊的经验做法，作者往往需要提交复现材料，代码格式、路径管理、模块注释、日志记录和结果输出通常都要求较高的规范性。

本仓库特别强调这一点：它不是只帮你“跑出结果”，而是尽量把你的项目代码整理到更接近正式复现文档的状态。

更具体地说，这套工作流希望帮助你：

- 下载并拆解权威文献公开的复现文档
- 模仿其中成熟的代码组织方式与注释风格
- 把自己的项目写成更规范、更清晰、更容易审查和复跑的形式

如果说很多工具停留在“把回归跑通”，那么这个仓库更关心的是：**你的代码能不能像一份合格的投稿复现材料那样站得住。**

### 3. 明确区分“咨询型任务”和“执行型任务”

很多研究场景并不需要智能体每次都重新做研究设计。

因此本仓库把任务默认分成两类：

- `执行型任务`：用户已经给出方案、变量或回归设定，直接进入清洗、构造、回归与输出
- `咨询型任务`：用户明确要求建议、优化策略、评估合理性，再去筛查手册和方法库

这种分流减少了无效往返，也更贴近真实研究协作。

### 4. 更强的项目隔离和目录契约

每个新项目默认都放在：

```text
projects/<project_slug>/
```

并按照固定结构组织：

```text
data/raw/
data/work/
data/final/
do/
logs/stata/
output/tables/
output/figures/
output/data/
output/manifests/
```

这意味着不同项目之间的数据、日志和产出不会混在一起，更适合长期滚动做多个经验研究项目。

### 5. 更完整的证据链意识

本仓库不把“完成任务”理解成一句结果摘要，而是尽量留下可以回看的执行证据：

- 运行过的 `.do`
- 使用过的输入数据
- 生成的 log
- 导出的表格与图形
- 导出的分析数据
- manifest 与 sidecar 说明

这对项目复盘、内部审阅、合作分工和正式复现都更有价值。

## 核心工作流

```mermaid
flowchart TD
    A["用户提出任务"] --> B{"任务类型"}
    B -->|执行型| C["进入 projects/<slug>/"]
    B -->|咨询型| D["筛查相关手册与 skill"]
    C --> E["清洗数据 / 合并数据 / 构造变量"]
    E --> F["通过 stata_runner 统一执行 do-file"]
    F --> G["输出日志、表格、图形、数据、manifest"]
    D --> H["返回策略建议与依据"]
    H --> C
```

## 仓库结构

```text
.
├── AGENTS.md
├── WORKFLOW_PROFILE.md
├── config/
│   └── stata.yml
├── docs/
│   ├── empirical_execution_protocol.md
│   ├── project_agent_template.md
│   ├── project_request_templates.md
│   └── stata_do_template.do
├── scripts/
│   ├── new-empirical-project.sh
│   └── validate-empirical-workbench.sh
├── stata_runner/
│   └── run_stata.py
├── projects/
│   └── demo_paper/
└── Awesome-Agent-Skills-for-Empirical-Research-main/
```

## 快速开始

### 0. 先补充上游仓库

如果你希望完整使用本仓库的咨询能力、方法支持和论文全流程手册，建议先下载并补充上游仓库：

```bash
git clone https://github.com/brycewang-stanford/Awesome-Agent-Skills-for-Empirical-Research.git
```

建议将其放入当前工作区，作为本仓库的上游方法底座使用。

### 1. 新建一个项目

```bash
bash scripts/new-empirical-project.sh --slug my_project
```

### 2. 把文件放到正确位置

- 原始数据：`projects/my_project/data/raw/`
- 中间数据：`projects/my_project/data/work/`
- 最终分析数据：`projects/my_project/data/final/`
- Stata 脚本：`projects/my_project/do/`

### 3. 统一运行 Stata

```bash
python stata_runner/run_stata.py --project my_project --do do/_template_main.do
```

### 4. 检查输出证据链

重点查看：

- `projects/my_project/logs/stata/`
- `projects/my_project/output/tables/`
- `projects/my_project/output/figures/`
- `projects/my_project/output/data/`
- `projects/my_project/output/manifests/`

## 如何理解与上游仓库的关系

最合适的理解不是“谁替代谁”，而是二者分工不同：

- 上游仓库提供的是更广的研究能力底座
- 本仓库提供的是更强的项目执行纪律

上游仓库的重要贡献在于：它把论文全流程的技能和方法尽可能系统地收集起来，为研究型智能体提供了能力范围。

本仓库的补充在于：把这些能力嵌入一个更适合日常项目生产、复现管理和投稿规范的执行框架中。

一句话概括：

- **上游仓库**更像“研究技能总库”
- **本仓库**更像“实证项目执行操作系统”

二者最好配合使用，而不是彼此替代。
