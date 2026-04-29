#!/usr/bin/env python3
"""Deterministic Stata runner with per-project evidence capture."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

try:
    import yaml
except ModuleNotFoundError as exc:  # pragma: no cover
    sys.stderr.write("PyYAML is required. Install it via `pip install pyyaml`.\n")
    raise

REPO_ROOT = Path(__file__).resolve().parents[1]

ALLOWED_EXT_DEST = {
    ".tex": "tables",
    ".csv": "tables",
    ".tsv": "tables",
    ".xlsx": "tables",
    ".xls": "tables",
    ".dta": "data",
    ".dct": "data",
    ".gph": "figures",
    ".png": "figures",
    ".pdf": "figures",
    ".svg": "figures",
    ".json": "manifests",
    ".txt": "manifests",
}

PATH_SCAN_EXTS = {".dta", ".csv", ".tsv", ".txt", ".xlsx", ".xls", ".do", ".log", ".gph", ".png", ".pdf"}
PATH_SCAN_RE = re.compile(r'"([^"]+)"|\'([^\']+)\'')
ALLOWED_DATA_PREFIXES = ["data/raw", "data/work", "data/final"]


def sha256sum(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot_files(root: Path) -> dict[str, int]:
    snap: dict[str, int] = {}
    for path in root.rglob("*"):
        if path.is_file():
            snap[str(path.resolve())] = path.stat().st_mtime_ns
    return snap


def detect_stata_version(cli_path: Path) -> str:
    try:
        result = subprocess.run(
            [str(cli_path), "-q"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        combined = (result.stdout or "") + ("\n" + result.stderr if result.stderr else "")
        stripped = combined.strip()
        if stripped:
            return stripped.splitlines()[0][:200]
    except Exception as exc:  # pragma: no cover
        return f"unavailable ({exc})"
    return "unavailable"


def tail_lines(path: Path, limit: int) -> List[str]:
    if not path.exists():
        return []
    with path.open("r", errors="replace") as fh:
        lines = fh.readlines()
    return [line.rstrip("\n") for line in lines[-limit:]]


def error_lines(path: Path, limit: int = 80) -> List[str]:
    if not path.exists():
        return []
    matches: List[str] = []
    patt = re.compile(r"r\(\d+\)", re.IGNORECASE)
    with path.open("r", errors="replace") as fh:
        for raw in fh:
            line = raw.strip()
            lower = line.lower()
            if patt.search(line) or " error" in lower or lower.startswith("error"):
                matches.append(line)
    return matches[-limit:]


def ensure_dir_writable(path: Path) -> bool:
    path.mkdir(parents=True, exist_ok=True)
    probe = path / f".write_test_{os.getpid()}"
    try:
        with probe.open("w") as fh:
            fh.write("ok")
        probe.unlink(missing_ok=True)
        return True
    except OSError:
        return False


def load_yaml(path: Path) -> Dict[str, Any]:
    with path.open("r") as fh:
        return yaml.safe_load(fh)


def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    merged = dict(base)
    for key, value in (override or {}).items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def is_path_like_candidate(candidate: str) -> bool:
    normalized = candidate.replace("\\", "/").strip()
    if not normalized:
        return False
    ext = Path(normalized).suffix.lower()
    return (
        "/" in normalized
        or ".." in normalized
        or normalized.startswith(".")
        or normalized.lower().startswith("data/")
        or ext in PATH_SCAN_EXTS
    )


def scan_do_paths(do_path: Path, allowed_prefixes: List[str], project_root: Path) -> Dict[str, Any]:
    detected = []
    suspect = []
    content = do_path.read_text(errors="ignore")
    for idx, line in enumerate(content.splitlines(), start=1):
        for match in PATH_SCAN_RE.finditer(line):
            candidate = match.group(1) or match.group(2)
            if not candidate:
                continue
            stripped_candidate = candidate.strip()
            if not stripped_candidate:
                continue
            if (
                stripped_candidate.startswith("$")
                or stripped_candidate.startswith("`")
                or "`" in stripped_candidate
                or "$" in stripped_candidate
            ):
                continue
            if not is_path_like_candidate(stripped_candidate):
                continue
            normalized = stripped_candidate.replace("\\", "/")
            ext = Path(normalized).suffix.lower()
            if ext and ext not in PATH_SCAN_EXTS and "/" not in normalized and ".." not in normalized:
                continue
            record = {"line": idx, "path": candidate}
            detected.append(record)
            allowed = False
            stripped = normalized.lstrip("./")
            for prefix in allowed_prefixes:
                if stripped.lower().startswith(prefix.lower()):
                    allowed = True
                    break
            if normalized.startswith("/") or re.match(r"^[a-zA-Z]:", normalized):
                try:
                    candidate_path = Path(normalized).resolve()
                    candidate_path.relative_to(project_root.resolve())
                    allowed = True
                except Exception:
                    allowed = False
            if ".." in normalized and not stripped.startswith("data"):
                allowed = False
            if not allowed:
                suspect.append(record)
    return {"detected": detected, "suspect": suspect}


def build_command(cli_path: Path, default_args: list[str], do_file: Path, passthrough: str | None) -> List[str]:
    cmd = [str(cli_path)] + list(default_args)
    cmd += ["do", str(do_file)]
    if passthrough:
        cmd += shlex.split(passthrough)
    return cmd


def make_run_id(do_file: Path, label: str | None = None) -> str:
    ts = dt.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    stem = do_file.stem.replace(" ", "_")
    if label:
        stem = label
    return f"{ts}_{stem}"


def git_commit() -> str | None:
    try:
        res = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            cwd=REPO_ROOT,
            check=True,
        )
        return res.stdout.strip()
    except subprocess.CalledProcessError:
        return None


def unique_path(dest_dir: Path, filename: str) -> Path:
    dest = dest_dir / filename
    counter = 1
    while dest.exists():
        dest = dest_dir / f"{Path(filename).stem}_{counter}{Path(filename).suffix}"
        counter += 1
    return dest


def resolve_primary_log_path(
    project_root: Path,
    do_path: Path,
    do_log_path: Path,
    runner_log_path: Path,
    before_snapshot: Dict[str, int],
) -> Path:
    batch_log_path = project_root / f"{do_path.stem}.log"
    candidates = [do_log_path, batch_log_path, runner_log_path]
    for candidate in candidates:
        if not candidate.exists() or candidate.stat().st_size == 0:
            continue
        previous_mtime = before_snapshot.get(str(candidate.resolve()))
        current_mtime = candidate.stat().st_mtime_ns
        if previous_mtime is None or current_mtime > previous_mtime:
            return candidate.resolve()
    for candidate in candidates:
        if candidate.exists() and candidate.stat().st_size > 0:
            return candidate.resolve()
    return runner_log_path.resolve()


def harvest_artifacts(
    before: Dict[str, int],
    project_root: Path,
    output_root: Path,
    run_id: str,
    log_path: Path,
) -> List[Dict[str, Any]]:
    collected: List[Dict[str, Any]] = []
    after = snapshot_files(project_root)
    for abs_path, mtime in after.items():
        prev = before.get(abs_path)
        if prev is not None and mtime <= prev:
            continue
        path = Path(abs_path)
        if not path.is_file():
            continue
        if path == log_path:
            continue
        ext = path.suffix.lower()
        category = ALLOWED_EXT_DEST.get(ext)
        if not category:
            continue
        dest_dir = output_root / category / run_id
        dest_dir.mkdir(parents=True, exist_ok=True)
        if dest_dir in path.parents:
            final_path = path
        else:
            final_path = unique_path(dest_dir, path.name)
            shutil.copy2(path, final_path)
        artifact = {
            "source": str(path),
            "stored_as": str(final_path),
            "relative_path": str(final_path.relative_to(project_root)),
            "category": category,
            "sha256": sha256sum(final_path),
        }
        collected.append(artifact)
    return collected


def write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as fh:
        json.dump(payload, fh, indent=2)


def preflight_report(
    project_root: Path,
    log_dir: Path,
    output_root: Path,
    manifest_dir: Path,
    cli_path: Path,
    config_snapshot: Dict[str, Any],
    do_path: Path,
    do_hash: str,
    capture_tail: int,
) -> Dict[str, Any]:
    checks = {}
    checks["repo_root"] = str(REPO_ROOT)
    checks["project_root"] = str(project_root)
    checks["do_file"] = {"path": str(do_path), "sha256": do_hash, "exists": do_path.exists()}
    checks["cli_path"] = {
        "path": str(cli_path),
        "exists": cli_path.exists(),
        "executable": os.access(cli_path, os.X_OK),
    }
    checks["config"] = config_snapshot
    writable = {}
    for path in [log_dir, output_root, output_root / "tables", output_root / "figures", output_root / "data", manifest_dir]:
        writable[str(path)] = ensure_dir_writable(path)
    checks["writable"] = writable
    checks["capture_tail_lines"] = capture_tail
    return checks


def main() -> int:
    parser = argparse.ArgumentParser(description="Reliable per-project Stata runner")
    parser.add_argument("--config", default="config/stata.yml", help="Path to global YAML config")
    parser.add_argument("--project", help="Project slug inside projects/", default=None)
    parser.add_argument("--do", dest="do_file", required=True, help="Path to .do file (relative to project root)")
    parser.add_argument("--args", dest="stata_args", help="Additional args passed to Stata", default=None)
    parser.add_argument("--label", help="Override run_id suffix", default=None)
    parser.add_argument("--dry-run", action="store_true", help="Only print command and preflight without executing")
    args = parser.parse_args()

    config_path = (REPO_ROOT / args.config).resolve()
    if not config_path.exists():
        sys.stderr.write(f"Config file not found: {config_path}\n")
        return 1
    base_config = load_yaml(config_path)

    projects_root = REPO_ROOT / base_config.get("paths", {}).get("projects_root", "projects")
    project_slug = args.project or base_config.get("runner", {}).get("default_project")
    if not project_slug:
        sys.stderr.write("--project is required (no default_project configured).\n")
        return 1
    project_root = (projects_root / project_slug).resolve()
    if not project_root.exists():
        sys.stderr.write(f"Project directory not found: {project_root}\n")
        return 1

    project_config_path = project_root / "config" / "stata.yml"
    if project_config_path.exists():
        project_config = load_yaml(project_config_path)
        config = deep_merge(base_config, project_config)
    else:
        config = base_config

    do_path = Path(args.do_file)
    if not do_path.is_absolute():
        do_path = (project_root / do_path).resolve()
    if not do_path.exists():
        sys.stderr.write(f"do file not found: {do_path}\n")
        return 1

    run_id = make_run_id(do_path, args.label)
    cli_path = Path(config["stata"]["cli_path"]).expanduser()
    default_args = config.get("stata", {}).get("default_args", [])
    log_dir = project_root / "logs" / "stata"
    output_root = project_root / "output"
    manifest_dir = output_root / "manifests"
    runner_log_path = (log_dir / f"{run_id}.log").resolve()
    do_log_path = (log_dir / f"{run_id}_do.log").resolve()

    config_snapshot = {
        "cli_path": str(cli_path),
        "mode": config.get("stata", {}).get("mode"),
        "default_args": default_args,
        "runner.fail_on_rc": config.get("runner", {}).get("fail_on_rc", True),
    }
    do_hash = sha256sum(do_path)
    capture_tail = config.get("runner", {}).get("capture_tail_lines", 120)
    path_scan = scan_do_paths(do_path, ALLOWED_DATA_PREFIXES, project_root)
    preflight = preflight_report(
        project_root,
        log_dir,
        output_root,
        manifest_dir,
        cli_path,
        config_snapshot,
        do_path,
        do_hash,
        capture_tail,
    )
    preflight["path_scan"] = path_scan

    print(f"[run_id={run_id}] Repo root: {REPO_ROOT}")
    print(f"[run_id={run_id}] Project root: {project_root}")
    print(f"[run_id={run_id}] do file: {do_path} (sha256={do_hash})")
    print(f"[run_id={run_id}] Stata CLI: {cli_path}")
    print(f"[run_id={run_id}] Config snapshot: {config_snapshot}")
    if path_scan["suspect"]:
        print("[Preflight] WARNING: detected potential out-of-bounds paths:")
        for item in path_scan["suspect"]:
            print(f"  line {item['line']}: {item['path']}")

    if not cli_path.exists():
        sys.stderr.write(f"Stata binary does not exist: {cli_path}\n")
        return 1
    if not os.access(cli_path, os.X_OK):
        sys.stderr.write(f"Stata binary is not executable: {cli_path}\n")
        return 1

    for ready_dir in [log_dir, output_root, output_root / "tables", output_root / "figures", output_root / "data", manifest_dir]:
        ensure_dir_writable(ready_dir)

    cmd = build_command(cli_path, default_args, do_path, args.stata_args)
    command_str = " ".join(shlex.quote(part) for part in cmd)
    print(f"[run_id={run_id}] Command: {command_str}")

    if args.dry_run:
        print("Dry run mode; exiting before execution.")
        return 0

    before_snapshot = snapshot_files(project_root)
    env = os.environ.copy()
    env["RUN_ID"] = run_id
    env["STATA_RUNNER_OUTPUT"] = str(output_root)
    env["STATA_RUNNER_LOG"] = str(runner_log_path)
    env["STATA_RUNNER_LOG_DIR"] = str(log_dir)
    env["STATA_RUNNER_LOG_PATH"] = str(runner_log_path)
    env["STATA_RUNNER_DO_LOG"] = str(do_log_path)
    env["STATA_RUNNER_MANIFEST_DIR"] = str(manifest_dir)
    env["STATA_RUNNER_PROJECT_ROOT"] = str(project_root)
    env["STATA_RUNNER_PROJECT"] = project_slug

    start_time = dt.datetime.utcnow().isoformat() + "Z"
    with runner_log_path.open("wb") as log_fh:
        proc = subprocess.run(
            cmd,
            stdout=log_fh,
            stderr=subprocess.STDOUT,
            cwd=project_root,
            env=env,
        )
        rc = proc.returncode
    stop_time = dt.datetime.utcnow().isoformat() + "Z"

    if runner_log_path.exists() and runner_log_path.stat().st_size == 0:
        runner_log_path.unlink()
    log_path = resolve_primary_log_path(project_root, do_path, do_log_path, runner_log_path, before_snapshot)

    artifacts = harvest_artifacts(before_snapshot, project_root, output_root, run_id, runner_log_path)
    log_tail = tail_lines(log_path, capture_tail)
    errors = error_lines(log_path)

    summary = {
        "run_id": run_id,
        "project": project_slug,
        "command": command_str,
        "return_code": rc,
        "do_file": str(do_path),
        "do_hash": do_hash,
        "log_path": str(log_path),
        "runner_log_path": str(runner_log_path),
        "output_root": str(output_root),
        "artifact_directories": {
            "tables": str((output_root / "tables" / run_id).resolve()),
            "figures": str((output_root / "figures" / run_id).resolve()),
            "data": str((output_root / "data" / run_id).resolve()),
            "manifests": str(manifest_dir.resolve()),
        },
        "artifacts": artifacts,
        "log_tail": log_tail,
        "error_lines": errors,
    }

    manifest = {
        "run_id": run_id,
        "project": project_slug,
        "timestamp_utc": start_time,
        "completed_utc": stop_time,
        "repo_root": str(REPO_ROOT),
        "project_root": str(project_root),
        "command": command_str,
        "return_code": rc,
        "do_file": str(do_path),
        "do_hash": do_hash,
        "preflight": preflight,
        "stata_cli_path": str(cli_path),
        "stata_cli_version": detect_stata_version(cli_path),
        "config_path": str(config_path),
        "log_path": str(log_path),
        "runner_log_path": str(runner_log_path),
        "do_log_path": str(do_log_path),
        "output_root": str(output_root),
        "artifact_dirs": summary["artifact_directories"],
        "artifacts": artifacts,
        "log_tail_preview": log_tail,
        "error_lines": errors,
        "git_commit": git_commit(),
    }

    summary_path = manifest_dir / f"{run_id}_summary.json"
    manifest_path = manifest_dir / f"{run_id}_manifest.json"
    write_json(summary_path, summary)
    write_json(manifest_path, manifest)
    print(f"Summary saved to {summary_path}")
    print(f"Manifest saved to {manifest_path}")
    if log_tail:
        print("--- LOG TAIL ---")
        for line in log_tail:
            print(line)
        print("--- END LOG TAIL ---")

    if errors:
        print("Detected potential error lines in log:")
        for line in errors[-10:]:
            print(f"  {line}")

    if config.get("runner", {}).get("fail_on_rc", True) and rc != 0:
        print("Non-zero return code; see log for details.", file=sys.stderr)
        return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
