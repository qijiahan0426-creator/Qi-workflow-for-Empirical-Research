# Workflow Profile: 实证工作专家

## Role

这个工作区是主实证项目台账，不是临时脚本堆放区。它负责把未来项目放进统一的 `projects/<project_slug>/` 目录结构，并保证任务按“咨询”与“执行”两类分流。

## Default Entry Points

- 阅读 `README.md`、`AGENTS.md`、`config/stata.yml`
- 新项目用 `scripts/new-empirical-project.sh`
- Stata 任务用 `stata_runner/run_stata.py`
- do-file 模板用 `docs/stata_do_template.do`

## Task Modes

- 执行型任务：
  - 直接承接文字版实证方案
  - 聚焦清洗、合并、回归、输出
- 咨询型任务：
  - 需要建议、优化、引用时才触发
  - 先查手册，再出建议

## Governance Rules

- 所有项目产物只落在对应 `projects/<project_slug>/`
- 不把项目文件写回 `stata操作员` 根目录
- 不把日志、数据、表图散落到主仓库根目录
- 结果汇报必须基于真实输出文件和 log
