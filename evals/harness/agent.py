"""Cho AI làm tool như một người dùng không biết code: gửi đề, AI hỏi lại thì trả lời bằng thông tin soạn sẵn."""
import json
import os
import shlex
import subprocess
import time
from pathlib import Path

FOLLOW_UP = "\n\nBạn cứ tự quyết các chi tiết còn lại và làm đến khi xong, không cần hỏi thêm."


def built(tool: Path, base: str) -> bool:
    """AI đã thật sự làm tool chưa (có commit mới hoặc đã sửa màn hình)."""
    def out(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=tool, capture_output=True, text=True).stdout.strip()
    return bool(out("rev-list", f"{base}..HEAD")) or bool(out("status", "--porcelain", "--", "src/"))


def _claude_cmd(message: str, model: str | None, budget: float, session: str | None) -> list[str]:
    cmd = ["claude", "-p", message, "--output-format", "json", "--dangerously-skip-permissions",
           # Bỏ cài đặt / plugin / hook cá nhân và MCP của máy chấm: chỉ đọc cài đặt trong thư mục tool
           "--setting-sources", "project,local", "--strict-mcp-config",
           "--max-budget-usd", str(budget)]
    if model:
        cmd += ["--model", model]
    if session:
        cmd += ["--resume", session]
    return cmd


def _parse(stdout: str) -> dict:
    for line in reversed(stdout.strip().splitlines()):
        try:
            data = json.loads(line)
        except ValueError:
            continue
        if isinstance(data, dict):
            return data
    return {"result": stdout[-2000:], "is_error": True}


def run(tool: Path, base: str, prompt: str, answers: str, *, model: str | None, budget: float,
        timeout: int, agent_cmd: str | None, env: dict, log: Path, max_rounds: int = 3) -> dict:
    """Trả về chỉ số của lần làm: số lượt hỏi lại, chi phí, số bước, thời gian, lỗi."""
    rounds, session, started = [], None, time.time()
    message = prompt
    for index in range(max_rounds):
        if agent_cmd:   # công cụ AI khác: một lượt, gửi kèm luôn thông tin trả lời
            text = prompt + "\n\n" + answers + FOLLOW_UP
            cmd = [part.replace("{prompt}", text) for part in shlex.split(agent_cmd)]
        else:
            cmd = _claude_cmd(message, model, budget, session)
        try:
            proc = subprocess.run(cmd, cwd=tool, capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=timeout, env={**os.environ, **env})
            data = _parse(proc.stdout) if not agent_cmd else {"result": proc.stdout[-4000:], "is_error": proc.returncode != 0}
        except subprocess.TimeoutExpired:
            data = {"result": "quá thời gian", "is_error": True, "timeout": True}
        rounds.append(data)
        with log.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({"round": index + 1, "cmd": cmd[:1], **data}, ensure_ascii=False) + "\n")
        session = data.get("session_id")
        if agent_cmd or built(tool, base) or not session or data.get("timeout"):
            break
        message = answers + FOLLOW_UP
    return {
        "rounds": len(rounds),
        "asked_questions": len(rounds) > 1,
        "cost_usd": round(sum(r.get("total_cost_usd") or 0 for r in rounds), 4),
        "turns": sum(r.get("num_turns") or 0 for r in rounds),
        "duration_s": round(time.time() - started, 1),
        "error": any(r.get("is_error") for r in rounds),
        "final_message": str(rounds[-1].get("result", ""))[-1500:] if rounds else "",
    }
