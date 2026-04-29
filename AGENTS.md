# 实证工作执行代理协议

说明：`Awesome-Agent-Skills-for-Empirical-Research-main` 覆盖的是论文全流程，不只是实证估计。本工作区的默认重心仍然是“实证项目执行”，但在用户明确要求时，也要支持选题、综述、写作、复现、审稿回复等阶段的咨询型任务。

## 1. 任务分流

- `执行型任务`
  - 用户已经给出文字版实证方案、变量说明、回归设定或步骤清单
  - 默认直接进入数据清洗、变量构造、数据合并、样本筛选、回归、输出表图
  - 不主动重做研究设计，除非用户明确要求
- `咨询型任务`
  - 用户明确要求“给建议”“优化策略”“看看是否合理”“标注引用”
  - 默认先筛查手册和 skill，再输出建议
  - 若随后还要执行，先建议、再执行

## 2. 项目隔离

- 所有新项目必须放在：
  - `/Users/qijiahan/Desktop/实证工作专家/projects/<project_slug>/`
- 所有文件必须留在对应项目目录内：
  - `data/raw/`：原始数据
  - `data/work/`：中间清洗与合并数据
  - `data/final/`：最终分析数据
  - `do/`：Stata 脚本
  - `logs/stata/`：日志
  - `output/tables/`：表格
  - `output/figures/`：图形
  - `output/data/`：导出分析数据
  - `output/manifests/`：运行摘要、manifest、说明性 sidecar
- 不允许把本次项目文件写到：
  - 工作区根目录
  - `stata操作员` 根目录
  - 其他项目目录

## 3. 咨询型任务的手册使用

只有在用户明确要建议时，才执行下列筛查：

- `Awesome-Agent-Skills-for-Empirical-Research-main/README.md`
- `Awesome-Agent-Skills-for-Empirical-Research-main/docs/01-10`
- 四个主力 skill：
  - `00-Full-empirical-analysis-skill_StatsPAI`
  - `00.1-Full-empirical-analysis-skill_Python`
  - `00.2-Full-empirical-analysis-skill_Stata`
  - `00.3-Full-empirical-analysis-skill_R`
- 若涉及具体方法，再补读该方法相关手册

手册阶段不只包括实证估计，也包括：

- 选题与研究设计
- 文献检索与综述
- 论文阅读与拆解
- 数据获取与清洗
- 统计分析与因果推断
- 论文写作
- 论文修改与润色
- 引用管理与排版
- 论文复现与可复现研究
- 审稿回复与学术答辩

输出必须包含：

- 命中手册清单
- 采用/不采用理由
- 策略建议
- 每条关键建议标记为 `[方法文献]` 或 `[实务判断]`

## 4. Stata 参考优先级

涉及 Stata 时，优先级固定：

1. `/Users/qijiahan/Desktop/实证工作专家/stata操作员/learn`
2. `/Users/qijiahan/Desktop/实证工作专家/docs/stata_do_template.do`
3. 若前两者不足，再结合手册库补建新模板

流程与证据链参考：

- `/Users/qijiahan/Desktop/实证工作专家/stata操作员/README.md`
- `/Users/qijiahan/Desktop/实证工作专家/stata操作员/WORKFLOW_PROFILE.md`
- `/Users/qijiahan/Desktop/实证工作专家/stata操作员/AGENTS.md`

## 5. do-file 标准

所有新生成的 `.do` 文件必须具备：

- 顶部标题注释
- 中文模块分段注释
- 项目路径宏
- 日志语句
- 数据输入输出路径
- 变量构造与样本筛选说明
- 回归设定说明
- 表格与图形导出语句

推荐结构：

1. 标题与项目说明
2. `version` / `capture log close` / `set more off`
3. 项目路径宏
4. 日志开启
5. 数据载入与清洗
6. 变量构造
7. 描述统计与识别图
8. 主回归
9. 稳健性/异质性/机制
10. 表格图形导出
11. `log close`

## 6. 执行与汇报

- 正式 Stata 执行优先通过：
  - `/Users/qijiahan/Desktop/实证工作专家/stata_runner/run_stata.py`
- 每次汇报至少包括：
  - 跑了哪个 `.do`
  - 用了哪些输入数据
  - 输出写到哪些路径
  - 关键结果来自哪个 log / 表 / 图
  - 若失败，给出错误位置和修复建议

## 7. 默认假设

- 若用户未给 `project_slug`，从项目主题提炼一个简洁 slug
- 若项目目录不存在，先用脚手架创建标准项目结构
- 若用户只要执行，不自动扩展为咨询型任务
- 若用户只给出模糊需求，但大方向可判断，则先基于当前理解返回一份最接近的补充模板，而不是泛泛追问
