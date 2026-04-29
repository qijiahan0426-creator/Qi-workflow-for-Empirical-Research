# Project AGENT

## 项目身份

- 项目名：`demo_paper`
- 项目根目录：`/Users/qijiahan/Desktop/实证工作专家/projects/demo_paper/`
- 研究阶段：`demo / smoke test`
- 当前任务类型：`执行`

## 本项目工作目标

- 演示主仓库下项目隔离式 Stata 工作流
- 验证 `.do`、日志、表格、数据、manifest 的标准落点

## 目录边界

- 原始数据：`data/raw/`
- 中间数据：`data/work/`
- 最终数据：`data/final/`
- do-file：`do/`
- 日志：`logs/stata/`
- 表格：`output/tables/`
- 图形：`output/figures/`
- 导出数据：`output/data/`
- manifest 和摘要：`output/manifests/`

## 当前约定

- 新增脚本优先遵循主仓库 `docs/stata_do_template.do`
- 涉及 Stata 风格时，参考 `stata操作员/learn`
- 本项目只用于结构与 runner 验证，不承载正式研究结论
