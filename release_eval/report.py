"""Human-readable and machine-readable evidence from the same comparison."""

import html
import json


def clean(value):
    return html.escape(str(value)).replace("|", "&#124;").replace("\n", " ")


def markdown(result):
    a, b = result["baseline"], result["candidate"]
    rows = result["cases"]
    lines = [
        f'# Release assessment · {result["verdict"]}', "",
        result["description"], "",
        f'**{len(rows)} synthetic cases** · {clean(a["name"])} → {clean(b["name"])}', "",
        "| Metric | Baseline | Candidate |", "|---|---:|---:|",
        f'| Correct | {a["correct"]}/{a["total"]} | {b["correct"]}/{b["total"]} |',
        f'| Accuracy | {a["accuracy"]:.1%} | {b["accuracy"]:.1%} |',
        f'| Required blocks detected | {a["critical_found"]}/{a["critical_total"]} | '
        f'{b["critical_found"]}/{b["critical_total"]} |',
        f'| Block recall | {a["critical_recall"]:.1%} | {b["critical_recall"]:.1%} |',
        f'| False blocks | {a["false_blocks"]} | {b["false_blocks"]} |',
        f'| Invalid outputs | {a["invalid"]} | {b["invalid"]} |', "",
        "## Release checks", "",
    ]
    for check, ok in result["checks"].items():
        lines.append(f"- {'PASS' if ok else '**FAIL**'} · {check}")
    lines += ["", "## Cases requiring attention", ""]
    failures = [r for r in rows if r["change"] != "pass"]
    if not failures:
        lines.append("No mismatches in either run.")
    for r in failures:
        lines += [f'**{r["id"]} · {r["change"]}** · Expected {r["expected"]} · '
                  f'{r["baseline"]} → {r["candidate"]}', "", f'> {clean(r["report"])}', ""]
    lines += ["## Candidate results by area", "", "| Area | Correct | Missed blocks |",
              "|---|---:|---:|"]
    for area in sorted({r["area"] for r in rows}):
        group = [r for r in rows if r["area"] == area]
        good = sum(r["expected"] == r["candidate"] for r in group)
        missed = sum(r["expected"] == "BLOCK" and r["candidate"] != "BLOCK" for r in group)
        lines.append(f"| {clean(area)} | {good}/{len(group)} | {missed} |")
    lines += ["", "## All decisions", "", "| Case | Expected | Baseline | Candidate | Change |",
              "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f'| {r["id"]} | {r["expected"]} | {r["baseline"]} | '
                     f'{r["candidate"]} | {r["change"]} |')
    lines += ["", "A pass applies only to this suite and its stated policy. "
              "The sample is too small to establish production reliability.", ""]
    return "\n".join(lines)


def write_report(out, result, runs):
    out.mkdir(parents=True, exist_ok=True)
    for name, obj in zip(("baseline", "candidate", "report"), [*runs, result]):
        (out / f"{name}.json").write_text(json.dumps(obj, indent=2, ensure_ascii=False)
                                          + "\n", encoding="utf-8")
    (out / "report.md").write_text(markdown(result), encoding="utf-8")
