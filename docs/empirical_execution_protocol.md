# 实证工作执行总协议

## 任务分流

- 执行型任务：用户已给出文字版实证方案，我只负责清洗数据、处理/合并数据、写带注释的 `.do`、跑回归、做结果分析、输出表图，不额外重做实证方案。
- 咨询型任务：用户明确要求“给建议/优化策略/检查方案”时，才调用相关 skill 和手册，给出方法建议与依据。

## 项目隔离

所有项目都在：

- `/Users/qijiahan/Desktop/实证工作专家/projects/<project_slug>/`

标准结构为：

- `config/`
- `data/raw/`
- `data/work/`
- `data/final/`
- `do/`
- `logs/stata/`
- `output/tables/`
- `output/figures/`
- `output/data/`
- `output/manifests/`
- `docs/`

## 咨询型任务的手册规则

仅在需要建议时：

1. 先筛查 `Awesome-Agent-Skills-for-Empirical-Research-main`
2. 至少检查：
   - `README.md`
   - `docs/01-10`
   - `00-Full-empirical-analysis-skill_StatsPAI`
   - `00.1-Full-empirical-analysis-skill_Python`
   - `00.2-Full-empirical-analysis-skill_Stata`
   - `00.3-Full-empirical-analysis-skill_R`
3. 再深读命中的特定方法手册

输出应包含：

- 命中手册清单
- 采用/不采用理由
- 策略建议
- `[方法文献]` 或 `[实务判断]` 标记

## Stata 执行规则

Stata 任务的风格和流程参考源：

1. `/Users/qijiahan/Desktop/实证工作专家/stata操作员/learn`
2. `/Users/qijiahan/Desktop/实证工作专家/docs/stata_do_template.do`
3. `/Users/qijiahan/Desktop/实证工作专家/stata操作员/{README.md,WORKFLOW_PROFILE.md,AGENTS.md}`

执行入口：

```bash
python /Users/qijiahan/Desktop/实证工作专家/stata_runner/run_stata.py --project <project_slug> --do do/<script>.do
```

## 输出要求

- `.do`：只放 `do/`
- `.log`：只放 `logs/stata/`
- 表格：只放 `output/tables/`
- 图形：只放 `output/figures/`
- 导出数据：只放 `output/data/`
- manifest、summary、说明 sidecar：只放 `output/manifests/`
