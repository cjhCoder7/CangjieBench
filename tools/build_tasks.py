"""Build the sandbox datasets and standalone Harbor tasks from the Cangjie sources."""

import argparse
import json
import os
import sys
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = Path(__file__).resolve().parent / "harbor"
DATASETS = Path("datasets")
TASKS = Path("tasks")


def read(path):
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        raise ValueError(f"Empty file: {path}")
    return text


def numbered(folder, suffix):
    """Return numeric file stems (or directory names) in source order."""
    paths = {}
    for path in folder.iterdir():
        if path.name.startswith("."):
            continue
        if suffix:
            if path.suffix != suffix:
                continue
            key = path.stem
        else:
            if not path.is_dir():
                continue
            key = path.name
        if not key.isdecimal() or str(int(key)) != key:
            raise ValueError(f"Expected a numeric ID: {path}")
        paths[key] = path
    if not paths:
        raise ValueError(f"No task files found in {folder}")
    return {key: paths[key] for key in sorted(paths, key=int)}


def source_records(folder, suite):
    is_class = suite == "ClassEval"
    prompts = numbered(folder / "prompts", ".cj" if is_class else ".txt")
    solutions = numbered(folder / "solutions", ".cj")
    tests = numbered(folder / "tests", "" if is_class else ".cj")
    for files, name in [(solutions, "solutions"), (tests, "tests")]:
        diff = prompts.keys() ^ files.keys()
        if diff:
            raise ValueError(f"{folder}: prompts and {name} disagree on IDs {sorted(diff)}")

    for key, prompt in prompts.items():
        if is_class:
            # Source group numbers can have gaps (e.g. ClassEval 55 has 0, 1, 3).
            test = [read(p) for p in numbered(tests[key], ".cj").values()]
        else:
            test = read(tests[key])
        yield {
            "id": key if is_class else int(key),
            "prompt": read(prompt),
            "solution": read(solutions[key]),
            "test": test,
        }


def harbor_files(suite, records, sdk_version=None):
    templates = TEMPLATES / suite.lower()
    if sdk_version:
        dockerfile = Template(read(TEMPLATES / "Dockerfile.multi.in")).substitute(
            sdk_version=sdk_version
        )
    else:
        dockerfile = read(TEMPLATES / "Dockerfile")
    solve = Template(read(TEMPLATES / "solve.sh.in"))
    metadata = Template(read(templates / "task.toml.in"))
    instruction = read(templates / "instruction.md")
    verifier = read(TEMPLATES / "test.multi.sh" if sdk_version else templates / "test.sh")
    is_class = suite == "ClassEval"
    marker = "__CANGJIEBENCH_CLASSEVAL_SOLUTION__" if is_class else "__CANGJIEBENCH_SOLUTION__"

    for row in records:
        task = TASKS / f"{suite.lower()}-{row['id']}"
        tests = row["test"] if is_class else [row["test"]]
        solution = row["solution"].rstrip("\n")
        if marker in solution.splitlines():
            raise ValueError(f"{task}: solution contains the shell heredoc delimiter")
        yield task / "task.toml", metadata.substitute(id=row["id"], test_count=len(tests))
        yield task / "instruction.md", instruction
        yield task / "environment/Dockerfile", dockerfile
        prompt = row["prompt"]
        yield task / "environment/main.cj", prompt if prompt.endswith("\n") else prompt + "\n"
        yield task / "solution/solve.sh", solve.substitute(marker=marker, solution=solution)
        yield task / "tests/test.sh", verifier

        # Legacy Harbor compiles separate files. Multi-SDK tasks use the HTTP runner.
        imports = "\n".join(line for line in solution.splitlines() if line.startswith("import "))
        prefix = imports + "\n\n" if imports else ""
        for index, test in enumerate(tests):
            name = f"test_{index:02}.cj" if is_class else "test_cases.cj"
            yield task / "tests" / name, test if sdk_version else prefix + test.strip() + "\n"


def build(root, sdk_version=None):
    outputs = {}
    for suite in ("HumanEval", "ClassEval"):
        records = list(source_records(root / DATASETS / suite.lower() / "cangjie", suite))
        if not sdk_version:
            outputs[DATASETS / f"{suite}_Cangjie.jsonl"] = "".join(
                json.dumps(record, ensure_ascii=False) + "\n" for record in records
            )
        outputs.update(harbor_files(suite, records, sdk_version))
        print(f"{suite}: {len(records)} tasks")
    return outputs


def sync(root, outputs, write=False):
    """Compare every generated file. Never delete a stale task or test automatically."""
    problems = []
    for relative, text in outputs.items():
        path = root / relative
        data = text.encode("utf-8")
        executable = path.suffix == ".sh" and os.name == "posix"
        if (
            path.is_file()
            and path.read_bytes() == data
            and (not executable or path.stat().st_mode & 0o100)
        ):
            continue
        if not write:
            problems.append(f"Missing or out of date: {relative}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        if executable:
            path.chmod(0o755)
        print(f"Updated {relative}")

    for task in (root / TASKS).glob("*"):
        if not task.is_dir() or task.name.startswith("."):
            continue
        if task.relative_to(root) / "task.toml" not in outputs:
            problems.append(f"Unexpected task: {task.relative_to(root)}")
            continue
        for test in task.glob("tests/test_*.cj"):
            if test.relative_to(root) not in outputs:
                problems.append(f"Unexpected test: {test.relative_to(root)}")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="check outputs without writing")
    mode.add_argument("--write", action="store_true", help="update generated files in place")
    parser.add_argument(
        "--sdk-version", choices=json.loads(read(ROOT / "docker/sdk/versions.json")),
        help="generate only Harbor tasks under build/harbor/<version>/tasks/ using the local toolchain",
    )
    args = parser.parse_args()
    target = ROOT / "build/harbor" / args.sdk_version if args.sdk_version else ROOT
    try:
        outputs = build(ROOT, args.sdk_version)
        problems = sync(target, outputs, write=args.write)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    if args.sdk_version:
        print(f"Harbor tasks: {target / TASKS}")
    print(f"All {len(outputs)} generated files are up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
