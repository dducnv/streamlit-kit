"""Chuẩn bị chỗ thử: chép khung (bản đang có trên máy) sang thư mục tạm NGOÀI repo, áp phiên bản, đặt file mẫu."""
import json
import shutil
import subprocess
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
EVALS = KIT / "evals"


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout.strip()


def kit_files() -> list[str]:
    """File của khung như tool mới nhận: file Git theo dõi + file mới chưa commit, trừ evals/ và file chỉ của repo khung."""
    import sys
    sys.path.insert(0, str(KIT))
    from scripts.update_base import KIT_ONLY_FILES
    names = git(KIT, "ls-files", "--cached", "--others", "--exclude-standard").splitlines()
    skip = KIT_ONLY_FILES   # gồm cả evals
    return [n for n in names if (KIT / n).is_file() and not n.startswith(skip)]


def apply_variant(tool: Path, variant: dict) -> None:
    for name in variant.get("remove", []):
        path = tool / name
        shutil.rmtree(path) if path.is_dir() else path.unlink(missing_ok=True)
    for name, content in variant.get("write", {}).items():
        (tool / name).parent.mkdir(parents=True, exist_ok=True)
        (tool / name).write_text(content, encoding="utf-8")


def prepare(root: Path, task_id: str, variant_name: str, build) -> tuple[Path, dict]:
    """Tạo root/tool-<task> (chỗ AI làm việc) + root/hidden (dữ liệu chấm, AI không thấy). Trả về (tool, spec)."""
    variants = json.loads((EVALS / "variants.json").read_text(encoding="utf-8"))
    tool = root / f"tool-{task_id.replace('_', '-')}"
    hidden = root / "hidden"
    for name in kit_files():
        (tool / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(KIT / name, tool / name)
    apply_variant(tool, variants[variant_name])
    spec = build(tool, hidden)
    git(tool, "init", "-q", "-b", "main")
    git(tool, "config", "user.name", "Eval")
    git(tool, "config", "user.email", "eval@localhost")
    git(tool, "add", "-A")
    git(tool, "commit", "-q", "-m", "Khung (bản thử)")
    # "Khung gốc" = bản sao cục bộ đúng bản này -> AI kiểm tra cập nhật khung cũng không kéo bản khác về
    mirror = root / "base.git"
    git(root, "clone", "-q", "--bare", str(tool), str(mirror))
    git(mirror, "branch", "stable", "main")
    git(tool, "remote", "add", "base", str(mirror))
    spec["base_sha"] = git(tool, "rev-parse", "HEAD")
    return tool, spec
