"""Regenerate the bilingual README charts from the published evaluation records."""

import csv
import json
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "assets" / "figures"
MODELS = {
    "GPT-5": "gpt-5",
    "Kimi-K2": "Kimi-K2-Instruct-0905",
    "Qwen3": "Qwen3-235B-A22B-Instruct-2507",
    "Qwen3-Coder": "Qwen3-Coder-480B-A35B-Instruct",
    "DeepSeek-V3": "DeepSeek-V3",
    "ERNIE-4.5": "ERNIE-4.5-300B-A47B",
}
DIRECT = "direct"
SYNTAX = "syntax_constrained"
METHODS = {
    DIRECT: ("Direct", "直接提示"),
    "rag_doc": ("RAG · Docs", "文档检索"),
    "rag_code": ("RAG · Code", "代码检索"),
    SYNTAX: ("Syntax guide", "语法约束"),
    "agent": ("Codex CLI", "Codex CLI"),
}
CATEGORIES = {
    "SYNTAX_FOREIGN_CONSTRUCT": ("Foreign syntax", "其他语言语法"),
    "API_LIBRARY_MISUSE": ("API misuse", "API 误用"),
    "TYPE_MUTABILITY_MISUSE": ("Type / mutability", "类型或可变性"),
    "LOGIC_ERROR": ("Logic error", "逻辑错误"),
    "DUPLICATE_DEFINITION_OR_HARNESS_CONFLICT": ("Name conflict", "定义或框架冲突"),
    "RUNTIME_EXCEPTION": ("Exception", "运行时异常"),
    "TIMEOUT": ("Timeout", "超时"),
}


def result_path(mode, method, model, suite, extension):
    folder = ROOT / "results" / mode / method
    suffix = {"rag_doc": "_doc", "rag_code": "_code"}.get(method, "")
    if method == "agent":
        model = "Codex_gpt5"
    return folder / f"{model}_{suite}{suffix}.jsonl.{extension}"


def pass_rate(mode, method, model="gpt-5"):
    passed = total = 0
    for suite in ("HumanEval", "ClassEval"):
        path = result_path(mode, method, model, suite, "summary.json")
        data = json.loads(path.read_text(encoding="utf-8"))
        passed += data["pass_count"]
        total += data["total"]
    return 100 * passed / total


def task_outcomes(suite):
    """Keep the same task at the same position, even if the records are shuffled."""
    dataset = ROOT / "datasets" / f"{suite}_Cangjie.jsonl"
    ids = [json.loads(line)["id"] for line in dataset.read_text(encoding="utf-8").splitlines()]
    ids.sort(key=int)
    if len(ids) != len(set(ids)):
        raise ValueError(f"Repeated task ID in {dataset}")
    symbols = {
        "passed": "pass",
        "compile_error": "error",
        "test_failure": "fail",
        "runtime_exception": "fail",
    }
    results = {}
    for method in METHODS:
        path = result_path("text_to_code", method, "gpt-5", suite, "records.jsonl")
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        rows.sort(key=lambda r: int(r["id"]))
        if [r["id"] for r in rows] != ids:
            raise ValueError(f"Task IDs in {path} do not match {dataset}")
        summary = result_path("text_to_code", method, "gpt-5", suite, "summary.json")
        counts = json.loads(summary.read_text(encoding="utf-8"))["failure_kind_counts"]
        if Counter(row["failure_kind"] for row in rows) != counts:
            raise ValueError(f"Outcomes in {path} do not match {summary}")
        results[method] = [symbols[row["failure_kind"]] for row in rows]
    return results


def failure_shares(method):
    # The original experiment labels are part of the published filenames.
    method = {DIRECT: "Direct", SYNTAX: "Syntax_Constrained"}[method]
    folder = ROOT / "results" / "error_analysis" / "glm-5.1"
    counts = Counter()
    for model in MODELS.values():
        for suite in ("HumanEval", "ClassEval"):
            path = folder / f"Text_to_Code__{method}__{model}_{suite}.jsonl.summary.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            if not data["is_complete"] or sum(data["label_counts"].values()) != data["actual_rows"]:
                raise ValueError(f"Incomplete labels in {path}")
            counts.update(data["label_counts"])
    if counts.keys() - CATEGORIES.keys():
        raise ValueError(f"Unmapped labels: {counts.keys() - CATEGORIES.keys()}")
    return {key: 100 * counts[key] / sum(counts.values()) for key in CATEGORIES}


STYLE = """
    text { font: 600 17px -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
           font-variant-numeric: tabular-nums; fill: #142f4a }
    .paper { fill: #f5f8fa }
    .grid { stroke: #d5e0e6; stroke-width: 1 }
    .tick { font-size: 14px; font-weight: 400; fill: #516579 }
    .first { fill: #255ca3 }
    .second { fill: #007862 }
    @media (max-width: 460px) {
      text.first, text.second { font-size: 20px }
      .tick { font-size: 16px }
    }
    @media (prefers-color-scheme: dark) {
      text { fill: #e5eef6 }
      .paper { fill: #121e2b }
      .grid { stroke: #304250 }
      .tick { fill: #aec1d2 }
      .first { fill: #82bcff }
      .second { fill: #5bdfb8 }
    }"""

MAP_STYLE = """
    .pass { color: #007c72 }
    .fail { color: #bd501e }
    .error { color: #92a6b6 }
    path.pass { stroke: currentColor; stroke-width: 5.3 }
    circle.fail { stroke: currentColor; stroke-width: 1.55; fill: none }
    path.error { stroke: currentColor; stroke-width: 3.4; stroke-linecap: round }
    .score { font-size: 20px; font-weight: 700; fill: #006c62 }
    .legend { font-size: 16px; font-weight: 500 }
    .legend tspan { fill: currentColor; stroke: currentColor; stroke-width: 1.6;
                    font-family: Arial, sans-serif; font-weight: 700 }
    @media (max-width: 480px) {
      .legend { font-size: 19px }
      .score { font-size: 21px }
    }
    @media (prefers-color-scheme: dark) {
      .pass { color: #50d9bc }
      .fail { color: #ff995d }
      .error { color: #597288 }
      .score { fill: #65dec2 }
    }"""


def task_map(lang, suffix, functions, classes):
    """Four lines of 41 functions and 21 classes give each task one mark per method."""
    title = ("GPT-5 on 248 Text-to-Code tasks", "GPT-5 在 248 道文本生成代码任务上的表现")[lang]
    function_x, class_x, score_x = 144, 460, 700
    width = score_x + 20
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 354" role="img">',
        f"  <title>{title}</title>",
        f"  <style>{STYLE}{MAP_STYLE}\n  </style>",
        f'  <rect width="{width}" height="354" rx="10" class="paper"/>',
        '  <text x="20" y="32">GPT-5</text>',
        f'  <text x="{function_x}" y="32">HumanEval · 164</text>',
        f'  <text x="{class_x}" y="32">ClassEval · 84</text>',
        f'  <text x="{score_x}" y="32" text-anchor="end">Pass@1</text>',
    ]

    def marks(x, y, states, columns):
        # Group the repeated squares and dots into paths to keep the SVG small.
        paths = {"pass": [], "error": []}
        for index, state in enumerate(states):
            cx, cy = x + index % columns * 7, y + index // columns * 7
            if state == "fail":
                svg.append(f'  <circle cx="{cx}" cy="{cy}" r="2" class="fail"/>')
            elif state == "pass":
                paths[state].append(f"M{cx - 2.5} {cy}h5")
            else:
                paths[state].append(f"M{cx} {cy}h0")
        for state, commands in paths.items():
            if commands:
                svg.append(f'  <path class="{state}" d="{"".join(commands)}"/>')

    for i, (method, name) in enumerate(METHODS.items()):
        y = 45 + 52 * i
        he, ce = functions[method], classes[method]
        if (len(he), len(ce)) != (164, 84):
            raise ValueError("Adjust the chart layout for the new suite sizes")
        rate = 100 * (he + ce).count("pass") / (len(he) + len(ce))
        svg.append(f'  <path d="M20 {y}H{score_x}" class="grid"/>')
        svg.append(f'  <text x="20" y="{y + 32}">{escape(name[lang])}</text>')
        marks(function_x + 3, y + 16, he, 41)
        marks(class_x + 3, y + 16, ce, 21)
        svg.append(
            f'  <text x="{score_x}" y="{y + 33}" text-anchor="end" class="score">{rate:.1f}%</text>'
        )

    svg.append(f'  <path d="M20 305H{score_x}" class="grid"/>')
    # One text anchor centers the whole legend at either font size and in both languages.
    legend = [
        ("pass", "■", ("Passed", "全部通过")),
        ("fail", "○", ("Compiled, tests failed", "编译成功，测试未通过")),
        ("error", "•", ("Compile error", "编译错误")),
    ]
    items = "".join(
        f'<tspan dx="{64 if i else 0}" class="{state}">{symbol}</tspan>\u2009 {labels[lang]}'
        for i, (state, symbol, labels) in enumerate(legend)
    )
    svg.append(f'  <text x="50%" y="335" text-anchor="middle" class="legend">{items}</text>')
    svg.append("</svg>\n")
    (FIGURES / f"tasks{suffix}.svg").write_text("\n".join(svg), encoding="utf-8")


def chart(stem, title, headers, rows, limit, *, connected=False):
    """Use paired bars for magnitudes or connected marks to highlight a change."""
    height = 59 + 45 * len(rows)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 {height}" role="img">',
        f"  <title>{escape(title)}</title>",
        f"  <style>{STYLE}\n  </style>",
        f'  <rect width="620" height="{height}" rx="10" class="paper"/>',
    ]

    def label(x, y, text, css="", anchor="start"):
        svg.append(
            f'  <text x="{x}" y="{y}" class="{css}" text-anchor="{anchor}">{escape(text)}</text>'
        )

    label(18, 31, headers[0])
    label(470, 31, headers[1], "first", "middle")
    label(565, 31, headers[2], "second", "middle")
    for i in range(5):
        x = 165 + 60 * i
        label(x, 31, f"{limit * i // 4}%", "tick", "middle")
        svg.append(f'  <path d="M{x} 45V{height - 14}" class="grid"/>')
    for i, (name, first, second) in enumerate(rows):
        for value in (first, second):
            if not 0 <= value <= limit:
                raise ValueError(f"{name}: {value} outside scale")
        y = 67 + 45 * i
        label(18, y + 6, name)
        if connected:
            start = 165 + 240 * first / limit
            end = 165 + 240 * second / limit
            svg.append(
                f'  <rect x="{min(start, end):.2f}" y="{y - 2}" width="{abs(end - start):.2f}" '
                'height="4" class="second" opacity="0.45"/>'
            )
            svg.append(f'  <circle cx="{start:.2f}" cy="{y}" r="6" class="first"/>')
            svg.append(
                f'  <rect x="{end - 6:.2f}" y="{y - 6}" width="12" height="12" rx="2" class="second"/>'
            )
        for value, offset, column, color in [
            (first, -10, 470, "first"),
            (second, 2, 565, "second"),
        ]:
            if not connected:
                svg.append(
                    f'  <rect x="165" y="{y + offset}" width="{240 * value / limit:.2f}" '
                    f'height="8" rx="2" class="{color}"/>'
                )
            label(column, y + 6, f"{value:.1f}%", color, "middle")
    svg.append("</svg>\n")
    (FIGURES / f"{stem}.svg").write_text("\n".join(svg), encoding="utf-8")


def sdk_warnings(lang, suffix, rows):
    """Show affected test groups, counting a group with several warnings only once."""
    heading = ("Groups with warnings", "出现编译警告的测试组")[lang]
    title = ("Test groups with compiler warnings by SDK", "各 SDK 中出现编译警告的测试组占比")[lang]
    height = 58 + 31 * len(rows)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 {height}" role="img">',
        f"  <title>{title}</title>",
        f"  <style>{STYLE}\n  </style>",
        f'  <rect width="620" height="{height}" rx="10" class="paper"/>',
        '  <text x="20" y="30">SDK</text>',
        '  <text x="111" y="30">stdx</text>',
        f'  <text x="215" y="30">{heading}</text>',
        f'  <text x="600" y="30" text-anchor="end">{("Share", "占比")[lang]}</text>',
        '  <path d="M20 43H600" class="grid"/>',
    ]
    for i, row in enumerate(rows):
        count, total = int(row["groups_with_warnings"]), int(row["matched_groups"])
        if not 0 <= count <= total or total == 0:
            raise ValueError(f"Invalid warning counts for SDK {row['sdk']}")
        y = 65 + 31 * i
        svg.extend([
            f'  <text x="20" y="{y}">{escape(row["sdk"])}</text>',
            f'  <text x="111" y="{y}">{escape(row["stdx"])}</text>',
            f'  <rect x="215" y="{y - 11}" width="202" height="10" rx="2" class="first" opacity="0.12"/>',
            f'  <rect x="215" y="{y - 11}" width="{202 * count / total:.2f}" height="10" rx="2" class="first"/>',
            f'  <text x="504" y="{y}" text-anchor="end">{count} / {total}</text>',
            f'  <text x="600" y="{y}" text-anchor="end" class="first">{count / total:.1%}</text>',
        ])
    svg.append("</svg>\n")
    (FIGURES / f"sdk_warnings{suffix}.svg").write_text("\n".join(svg), encoding="utf-8")


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    functions, classes = task_outcomes("HumanEval"), task_outcomes("ClassEval")
    scores = [
        (name, pass_rate("text_to_code", DIRECT, model), pass_rate("text_to_code", SYNTAX, model))
        for name, model in MODELS.items()
    ]
    direct, syntax = failure_shares(DIRECT), failure_shares(SYNTAX)
    with (ROOT / "results/sdk_compatibility/alignment.csv").open(encoding="utf-8", newline="") as f:
        alignment = list(csv.DictReader(f))
    for lang, suffix in enumerate(("", "_zh")):
        task_map(lang, suffix, functions, classes)
        sdk_warnings(lang, suffix, alignment)
        pair = (METHODS[DIRECT][lang], ("Syntax", "语法约束")[lang])
        chart(
            "syntax" + suffix,
            ("Text-to-Code Pass@1 by model", "各模型的文本生成代码首次通过率")[lang],
            (("Model", "模型")[lang], *pair),
            scores,
            60,
            connected=True,
        )
        chart(
            "methods" + suffix,
            ("GPT-5 Pass@1 by method", "GPT-5 在各方法下的首次通过率")[lang],
            (("Method", "方法")[lang], "T2C", "C2C"),
            [
                (name[lang], pass_rate("text_to_code", key), pass_rate("code_to_code", key))
                for key, name in METHODS.items()
            ],
            80,
        )
        chart(
            "failures" + suffix,
            ("Share of Text-to-Code failures", "文本生成代码任务中各类错误占失败样本的比例")[lang],
            (("Failure", "错误类型")[lang], *pair),
            [(name[lang], direct[key], syntax[key]) for key, name in CATEGORIES.items()],
            100,
        )


if __name__ == "__main__":
    main()
