# Demo Paper Workflow

This project showcases the standard per-paper layout used by the Stata runner. Key directories:

- `config/`: overrides (if any) for this paper.
- `data/raw`, `data/work`, `data/final`: staged datasets (raw is read-only, work/final writable).
- `do/`: all Stata scripts for this paper.
- `logs/stata`: run-specific logs written by the runner.
- `output/tables|figures|data|manifests`: harvested artifacts grouped by type; each run is isolated under its `run_id/`.
- `docs/`: supplementary documentation (e.g., draft notes, appendix copies).

To execute the smoke test:

```bash
python ../../stata_runner/run_stata.py --project demo_paper --do do/_smoke_test.do
```
