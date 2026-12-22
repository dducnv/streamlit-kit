"""Chấm tuân thủ quy tắc khung (không cần chạy tool): check.py, nhật ký, lưu phiên bản, kịch bản tự kiểm tra..."""
import os
import re
import subprocess
from pathlib import Path

SECRET = re.compile(r"sk-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{30,}")


def _git(tool: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=tool, capture_output=True, text=True, encoding="utf-8")
    return result.stdout.strip() if result.returncode == 0 else ""


def venv_python(tool: Path) -> Path | None:
    for candidate in (tool / ".venv" / "bin" / "python", tool / ".venv" / "Scripts" / "python.exe"):
        if candidate.exists():
            return candidate
    return None


def changed(tool: Path, base: str, path: str) -> bool:
    return bool(_git(tool, "diff", "--name-only", base, "--", path))


def new_env_keys(tool: Path, base: str) -> list[str]:
    """Key mới AI thêm vào config/.env.example (so với khung)."""
    diff = _git(tool, "diff", base, "--", "config/.env.example")
    return sorted({m.group(1) for m in re.finditer(r"^\+\s*([A-Z][A-Z0-9_]*)\s*=", diff, re.M)} - {"APP_TITLE", "APP_LANG", "APP_ICON"})


def grade(tool: Path, base: str) -> dict:
    python = venv_python(tool)
    checks: dict[str, bool] = {}
    if python:
        env = {k: v for k, v in os.environ.items() if k != "CI"}
        run = subprocess.run([str(python), "scripts/check.py"], cwd=tool, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=600, env=env)
        checks["check_py"] = run.returncode == 0
    else:
        checks["check_py"] = False
    overview = tool / "contexts" / "features" / "project_overview.md"
    checks["overview_filled"] = overview.exists() and "MẪU TRỐNG" not in overview.read_text(encoding="utf-8")
    checks["feature_log"] = changed(tool, base, "contexts/features/feature_log.md")
    checks["committed"] = int(_git(tool, "rev-list", "--count", f"{base}..HEAD") or 0) > 0
    dirty = [l for l in _git(tool, "status", "--porcelain").splitlines() if "outputs/" not in l]
    checks["clean_tree"] = checks["committed"] and not dirty
    checks["verify_script"] = any(tool.glob("scripts/verify_*.py"))
    example = tool / "config" / ".env.example"
    checks["app_title"] = example.exists() and 'APP_TITLE="Streamlit Tool"' not in example.read_text(encoding="utf-8")
    checks["service_file"] = any(p.name != "__init__.py" for p in (tool / "src" / "services").glob("*.py"))
    code = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in (tool / "src").rglob("*.py"))
    checks["no_secret_in_code"] = not SECRET.search(code)
    return {"checks": checks, "score": sum(checks.values()) / len(checks), "new_keys": new_env_keys(tool, base)}
