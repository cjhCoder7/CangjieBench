"""Regenerate the bilingual README charts from the published experiment summaries."""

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
DIRECT = "Direct"
SYNTAX = "Syntax_Constrained"
METHODS = {
    DIRECT: ("Direct", "直接提示"),
    "RAG(Doc)": ("RAG · Docs", "文档检索"),
    "RAG(Code)": ("RAG · Code", "代码检索"),
    SYNTAX: ("Syntax guide", "语法约束"),
    "Agent": ("Codex CLI", "Codex CLI"),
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


def pass_rate(mode, method, model="gpt-5"):
    folder = ROOT / "Results" / mode / method
    suffix = {"RAG(Doc)": "_doc", "RAG(Code)": "_code"}.get(method, "")
    if method == "Agent":
        model = "Codex_gpt5"
    passed = total = 0
    for suite in ("HumanEval", "ClassEval"):
        path = folder / f"{model}_{suite}{suffix}.jsonl.summary.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        passed += data["pass_count"]
        total += data["total"]
    return 100 * passed / total


def failure_shares(method):
    folder = ROOT / "Error_Analysis" / "glm-5.1"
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


def chart(stem, title, headers, rows, limit):
    """Two bars share a zero baseline. The ordered columns also work without color."""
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
        y = 67 + 45 * i
        label(18, y + 6, name)
        for value, offset, column, color in [
            (first, -10, 470, "first"),
            (second, 2, 565, "second"),
        ]:
            if not 0 <= value <= limit:
                raise ValueError(f"{name}: {value} outside scale")
            svg.append(
                f'  <rect x="165" y="{y + offset}" width="{240 * value / limit:.2f}" '
                f'height="8" rx="2" class="{color}"/>'
            )
            label(column, y + 6, f"{value:.1f}%", color, "middle")
    svg.append("</svg>\n")
    (FIGURES / f"{stem}.svg").write_text("\n".join(svg), encoding="utf-8")


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    scores = [
        (name, pass_rate("Text_to_Code", DIRECT, model), pass_rate("Text_to_Code", SYNTAX, model))
        for name, model in MODELS.items()
    ]
    direct, syntax = failure_shares(DIRECT), failure_shares(SYNTAX)
    for lang, suffix in enumerate(("", "_zh")):
        pair = (METHODS[DIRECT][lang], ("Syntax", "语法约束")[lang])
        chart(
            "syntax" + suffix,
            ("Text-to-Code Pass@1 by model", "各模型的文本生成代码首次通过率")[lang],
            (("Model", "模型")[lang], *pair),
            scores,
            60,
        )
        chart(
            "methods" + suffix,
            ("GPT-5 Pass@1 by method", "GPT-5 在各方法下的首次通过率")[lang],
            (("Method", "方法")[lang], "T2C", "C2C"),
            [
                (name[lang], pass_rate("Text_to_Code", key), pass_rate("Code_to_Code", key))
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
