********************************************************************************
******************** Demo Paper Smoke Test *************************************
********************************************************************************
*
*  描述：演示规范化 Stata 脚本结构，含路径宏、日志、环境变量、输出约定。
*  注意：遵循仓库 AGENTS 协议，只通过 run_stata.py 运行。
********************************************************************************

version 18
capture log close _all
set more off

********************************************************************************
**** 1. 固定路径宏 *************************************************************
********************************************************************************
local project_root "/Users/qijiahan/Desktop/实证工作专家/projects/demo_paper"
if "`c(pwd)'" != "`project_root'" local project_root "`c(pwd)'"
local run_id : env RUN_ID
if "`run_id'" == "" local run_id = "manual"
local out_root : env STATA_RUNNER_OUTPUT
if "`out_root'" == "" local out_root = "`project_root'/output"
local do_log_path : env STATA_RUNNER_DO_LOG
if "`do_log_path'" == "" local do_log_path "`project_root'/logs/stata/`run_id'_do.log"
local manifest_dir : env STATA_RUNNER_MANIFEST_DIR
if "`manifest_dir'" == "" local manifest_dir "`project_root'/output/manifests"
local table_dir = "`out_root'/tables/`run_id'"
local data_dir  = "`out_root'/data/`run_id'"
local log_dir   "`project_root'/logs/stata"

foreach dir in "`table_dir'" "`data_dir'" "`log_dir'" "`manifest_dir'" {
    capture noisily mkdir "`dir'"
}

log using "`do_log_path'", replace text

********************************************************************************
**** 2. 数据生成 ***************************************************************
********************************************************************************
set obs 50
gen id = _n
set seed 19861102
gen x = runiform()
gen u = rnormal()
gen y = 2 + 0.8 * x + u

label var x "Demo covariate"
label var y "Demo outcome"

********************************************************************************
**** 3. 回归模型 ***************************************************************
********************************************************************************
global controls x
reg y x
est store baseline

matrix R = r(table)

********************************************************************************
**** 4. 产物输出 ***************************************************************
********************************************************************************
* 表格：导出回归预览
esttab baseline using "`table_dir'/regression_preview.rtf", replace se b(3) se(3)
export delimited id x y using "`table_dir'/regression_preview.csv", replace

* 数据：保存模拟数据
save "`data_dir'/smoke_results.dta", replace

* 摘要：写入一份简短 JSON（供人工查阅）
file open summary using "`manifest_dir'/`run_id'_smoke_summary.txt", write replace
file write summary "run_id=`run_id'" _n
file write summary "table_dir=`table_dir'" _n
file write summary "data_dir=`data_dir'" _n
file close summary

log close _all

********************************************************************************
**** 结束 *********************************************************************
********************************************************************************
