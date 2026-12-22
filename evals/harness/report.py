"""Tổng hợp results.jsonl thành report.md: so sánh các phiên bản quy tắc."""
import json
from collections import defaultdict
from pathlib import Path


def _avg(values: list) -> float:
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else 0.0


def _why(r: dict) -> str:
    app = r.get("app", {})
    if app.get("crash"):
        return "tool không chạy được: " + app["crash"][:120]
    if "api" in app:
        return "API: " + ", ".join(k for k, v in app["api"].items() if v is False)
    flow = app.get("flow", {})
    reasons = []
    if flow.get("exceptions"):
        reasons.append("lỗi khi chạy: " + flow["exceptions"][0][:100])
    missing = [f for f, ok in zip(r.get("facts", []), flow.get("facts", [])) if not ok]
    if missing:
        reasons.append(f"sai/thiếu {len(missing)} đáp án, vd {missing[0]}")
    bad = app.get("bad_upload", {})
    if bad and not bad.get("friendly"):
        reasons.append("file sai mẫu không báo lỗi dễ hiểu")
    if bad.get("exceptions"):
        reasons.append("file sai mẫu làm tool lỗi")
    return "; ".join(reasons) or "?"


def write(results_dir: Path) -> Path:
    rows = [json.loads(l) for l in (results_dir / "results.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    by_variant = defaultdict(list)
    for r in rows:
        by_variant[r["variant"]].append(r)
    out = [f"# Kết quả bài thử — {results_dir.name}", "",
           "| Phiên bản | Số lần | Làm đúng | Điểm đáp án | Tuân thủ khung | Hỏi lại | Chi phí TB ($) | Thời gian TB (phút) |",
           "|---|---|---|---|---|---|---|---|"]
    for variant, items in by_variant.items():
        out.append(f"| {variant} | {len(items)} | {sum(r['pass'] for r in items)}/{len(items)} "
                   f"| {_avg([r['app'].get('fact_score') for r in items]):.0%} "
                   f"| {_avg([r['static']['score'] for r in items]):.0%} "
                   f"| {sum(r['agent'].get('asked_questions', False) for r in items)}/{len(items)} "
                   f"| {_avg([r['agent'].get('cost_usd') for r in items]):.2f} "
                   f"| {_avg([r['agent'].get('duration_s') for r in items]) / 60:.1f} |")
    tasks = sorted({r["task"] for r in rows})
    out += ["", "## Theo bài thử (đúng / số lần)", "", "| Bài | " + " | ".join(by_variant) + " |",
            "|---|" + "---|" * len(by_variant)]
    for task in tasks:
        cells = []
        for items in by_variant.values():
            mine = [r for r in items if r["task"] == task]
            cells.append(f"{sum(r['pass'] for r in mine)}/{len(mine)}" if mine else "-")
        out.append(f"| {task} | " + " | ".join(cells) + " |")
    checks = sorted({c for r in rows for c in r["static"]["checks"]})
    out += ["", "## Tuân thủ quy tắc khung (tỉ lệ đạt)", "", "| Mục | " + " | ".join(by_variant) + " |",
            "|---|" + "---|" * len(by_variant)]
    for check in checks:
        out.append(f"| {check} | " + " | ".join(
            f"{_avg([float(r['static']['checks'].get(check, False)) for r in items]):.0%}" for items in by_variant.values()) + " |")
    failed = [r for r in rows if not r["pass"]]
    if failed:
        out += ["", "## Lần trượt", ""]
        out += [f"- **{r['variant']} / {r['task']} #{r['rep']}**: {_why(r)} — `{r['workspace']}`" for r in failed]
    path = results_dir / "report.md"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return path
