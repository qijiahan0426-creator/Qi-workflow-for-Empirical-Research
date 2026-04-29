********************************************************************************
******************** <Project Title> *******************************************
********************************************************************************
*
*  作者/团队：<Names or Project Owner>
*  描述：<Brief purpose>
*  运行方式：python stata_runner/run_stata.py --project <paper_slug> --do do/<file>.do
********************************************************************************

version 18
capture log close _all
set more off

********************************************************************************
**** 1. 项目路径与运行环境 *****************************************************
********************************************************************************
local project_root "/Users/qijiahan/Desktop/实证工作专家/projects/<project_slug>"
if "`c(pwd)'" != "`project_root'" local project_root "`c(pwd)'"
local run_id : env RUN_ID
if "`run_id'" == "" local run_id = "manual"
local out_root : env STATA_RUNNER_OUTPUT
if "`out_root'" == "" local out_root = "`project_root'/output"
local do_log_path : env STATA_RUNNER_DO_LOG
if "`do_log_path'" == "" local do_log_path "`project_root'/logs/stata/`run_id'_do.log"
local manifest_dir : env STATA_RUNNER_MANIFEST_DIR
if "`manifest_dir'" == "" local manifest_dir "`project_root'/output/manifests"

local raw_dir      "`project_root'/data/raw"
local work_dir     "`project_root'/data/work"
local final_dir    "`project_root'/data/final"
local do_dir       "`project_root'/do"
local log_dir      "`project_root'/logs/stata"
local table_dir    "`out_root'/tables/`run_id'"
local figure_dir   "`out_root'/figures/`run_id'"
local output_dir   "`out_root'/data/`run_id'"
local docs_dir     "`project_root'/docs"

foreach dir in "`work_dir'" "`final_dir'" "`log_dir'" "`table_dir'" "`figure_dir'" "`output_dir'" "`manifest_dir'" {
    capture noisily mkdir "`dir'"
}
log using "`do_log_path'", replace text

********************************************************************************
**** 2. 数据载入与清洗 ********************************************************
********************************************************************************
* 示例：
* use "`raw_dir'/sample.dta", clear
* keep ...
* merge 1:1 id year using "`work_dir'/other_sample.dta"
* label var ...
* save "`work_dir'/clean_sample.dta", replace

********************************************************************************
**** 3. 宏与回归设定 **********************************************************
********************************************************************************
global controls var1 var2 var3
global fe id year

********************************************************************************
**** 4. 描述统计、识别图与主分析 **********************************************
********************************************************************************
* 描述统计示例：
* tabstat y x1 x2, stat(n mean sd p50 min max)
*
* 回归示例：
* reg y x $controls, a($fe)
* est store m1

********************************************************************************
**** 5. 表格、图形、分析数据与摘要输出 *****************************************
********************************************************************************
* esttab m1 using "`table_dir'/table1.rtf", replace se b(3) se(3)
* graph export "`figure_dir'/fig1.pdf", replace
* save "`output_dir'/analysis_data.dta", replace
*
* file open summary using "`manifest_dir'/`run_id'_summary.txt", write replace
* file write summary "run_id=`run_id'" _n
* file write summary "table_dir=`table_dir'" _n
* file write summary "figure_dir=`figure_dir'" _n
* file write summary "output_dir=`output_dir'" _n
* file close summary

log close _all

********************************************************************************
**** END ***********************************************************************
********************************************************************************
