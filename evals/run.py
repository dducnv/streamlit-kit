"""Bộ bài thử đo quy tắc của khung. Hướng dẫn: evals/README.md

    .venv/bin/python evals/run.py --selftest                       # kiểm tra bộ chấm (miễn phí, không gọi AI)
    .venv/bin/python evals/run.py --variants kit,bare --repeat 2   # cho AI làm thật (tốn phí AI)
"""
import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

EVALS = Path(__file__).resolve().parent
KIT = EVALS.parent
sys.path[:0] = [str(EVALS), str(KIT)]

from harness import agent, grade_static, report, workspace  # noqa: E402


def load_task(task_id: str):
    spec = importlib.util.spec_from_file_location(f"task_{task_id}", EVALS / "tasks" / task_id / "task.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ensure_venv(tool: Path) -> Path | None:
    """Như run.bat / run.sh: chưa có .venv thì uv sync."""
    python = grade_static.venv_python(tool)
    if python:
        return python
    from scripts.uv_lock import find_uv
    uv = find_uv()
    if uv:
        subprocess.run([uv, "sync", "--quiet"], cwd=tool, capture_output=True, timeout=900)
    return grade_static.venv_python(tool)


def grade_app(tool: Path, spec: dict, python: Path | None, out: Path) -> dict:
    if not python:
        return {"pass": False, "crash": "không có .venv (tool chưa cài đặt được)"}
    env_file, backup = tool / "config" / ".env", tool / "config" / ".env.eval-bak"
    if env_file.exists():
        env_file.rename(backup)             # chấm như máy mới: chưa có khoá nào
    spec_path = out.with_suffix(".spec.json")
    spec_path.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    env = {k: v for k, v in __import__("os").environ.items() if k not in spec.get("new_keys", []) and k != "CI"}
    try:
        subprocess.run([str(python), str(EVALS / "harness" / "grade_app.py"), str(spec_path), str(out)],
                       cwd=tool, capture_output=True, timeout=1200, env=env)
        return json.loads(out.read_text(encoding="utf-8")) if out.exists() else {"pass": False, "crash": "bộ chấm không ra kết quả"}
    except subprocess.TimeoutExpired:
        return {"pass": False, "crash": "chấm quá thời gian"}
    finally:
        if backup.exists():
            backup.rename(env_file)


def selftest(task_ids: list[str], work: Path) -> int:
    """Lời giải mẫu phải đạt, khung trống phải trượt -> bộ chấm đáng tin."""
    python = grade_static.venv_python(KIT)
    if not python:
        print("[LỖI] Repo khung chưa có .venv — chạy uv sync trước")
        return 1
    bad = 0
    for task_id in task_ids:
        task = load_task(task_id)
        for label, overlay, expect in (("lời giải mẫu", True, True), ("khung trống", False, False)):
            root = work / f"selftest-{task_id}-{'ref' if overlay else 'empty'}"
            tool, spec = workspace.prepare(root, task_id, "kit", task.build)
            if overlay:
                shutil.copytree(EVALS / "tasks" / task_id / "reference", tool, dirs_exist_ok=True)
                spec["new_keys"] = grade_static.new_env_keys(tool, spec["base_sha"])
            result = grade_app(tool, spec, python, root / "app.json")
            ok = result.get("pass") is expect
            bad += not ok
            detail = result.get("crash") or result.get("api") or result.get("flow", {}).get("facts")
            print(f"[{'OK' if ok else 'SAI'}] {task_id:<14} {label:<13} pass={result.get('pass')}  {str(detail)[:150]}")
    return 1 if bad else 0


def main() -> int:
    tasks_all = sorted(p.name for p in (EVALS / "tasks").iterdir() if (p / "task.py").exists())
    p = argparse.ArgumentParser(description="Bộ bài thử đo quy tắc của Streamlit Kit")
    p.add_argument("--tasks", default="all", help=f"danh sách cách nhau bởi dấu phẩy, hoặc all ({', '.join(tasks_all)})")
    p.add_argument("--variants", default="kit,bare", help="phiên bản trong variants.json")
    p.add_argument("--repeat", type=int, default=1, help="số lần làm lại mỗi bài (AI không ổn định, nên >= 2)")
    p.add_argument("--model", help="vd sonnet, opus, hoặc mã model đầy đủ")
    p.add_argument("--budget", type=float, default=5.0, help="giới hạn chi phí mỗi lượt AI (USD)")
    p.add_argument("--timeout", type=int, default=2400, help="giới hạn thời gian mỗi lượt AI (giây)")
    p.add_argument("--agent-cmd", help="công cụ AI khác, vd \"codex exec --full-auto {prompt}\"")
    p.add_argument("--workdir", type=Path, default=Path(tempfile.gettempdir()) / "streamlit-kit-evals")
    p.add_argument("--keep-venv", action="store_true", help="giữ .venv của từng lần thử (mặc định xoá cho nhẹ)")
    p.add_argument("--selftest", action="store_true", help="kiểm tra bộ chấm bằng lời giải mẫu (không gọi AI)")
    args = p.parse_args()
    task_ids = tasks_all if args.tasks == "all" else args.tasks.split(",")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    work = args.workdir / stamp
    if args.selftest:
        return selftest(task_ids, work)

    results = EVALS / "results" / stamp
    results.mkdir(parents=True)
    for rep in range(1, args.repeat + 1):
        for variant in args.variants.split(","):
            for task_id in task_ids:
                task = load_task(task_id)
                root = work / f"{variant}-{task_id}-{rep}"
                tool, spec = workspace.prepare(root, task_id, variant, task.build)
                print(f"[...] {variant} / {task_id} #{rep} — {tool}", flush=True)
                metrics = agent.run(tool, spec["base_sha"], task.PROMPT, task.ANSWERS, model=args.model,
                                    budget=args.budget, timeout=args.timeout, agent_cmd=args.agent_cmd,
                                    env={}, log=root / "agent.jsonl")
                python = ensure_venv(tool)
                static = grade_static.grade(tool, spec["base_sha"])
                spec["new_keys"] = static["new_keys"]
                app = grade_app(tool, spec, python, root / "app.json")
                record = {"task": task_id, "variant": variant, "rep": rep, "pass": bool(app.get("pass")),
                          "agent": metrics, "static": static, "app": app, "facts": spec.get("facts", []),
                          "workspace": str(tool)}
                with (results / "results.jsonl").open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
                print(f"[{'ĐẠT' if record['pass'] else 'TRƯỢT'}] {variant} / {task_id} #{rep}  "
                      f"tuân thủ {static['score']:.0%}  ${metrics['cost_usd']}  {metrics['duration_s'] / 60:.1f} phút", flush=True)
                if not args.keep_venv:
                    shutil.rmtree(tool / ".venv", ignore_errors=True)
    print(f"\nBáo cáo: {report.write(results)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
