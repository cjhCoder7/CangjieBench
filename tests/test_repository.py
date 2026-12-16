"""Check links between the published sources, guides and evaluation records."""

import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


class RepositoryTests(unittest.TestCase):
    def test_local_document_links(self):
        # Limit this to project guides. Corpora, prompts and tasks contain study inputs.
        guides = [
            *ROOT.glob("README*.md"),
            *(ROOT / "docs").glob("*.md"),
            *(ROOT / "datasets").glob("README*.md"),
            *(ROOT / "prompts").glob("README*.md"),
            *(ROOT / "corpora/code").glob("README*.md"),
            *RESULTS.rglob("*.md"),
        ]
        links = re.compile(r'(?:\]\(|(?:href|src|srcset)=")(\.\.?/[^")#\s]+)')
        for guide in guides:
            for link in links.findall(guide.read_text(encoding="utf-8")):
                target = guide.parent / unquote(link)
                self.assertTrue(target.exists(), f"{guide.relative_to(ROOT)} links to {link}")

    def test_summary_paths(self):
        for path in RESULTS.rglob("*.summary.json"):
            summary = json.loads(path.read_text(encoding="utf-8"))
            keys = ("output_file",) if "output_file" in summary else ("input_file", "records_file")
            for key in keys:
                target = RESULTS / summary[key]
                self.assertTrue(target.is_file(), f"{path.name} references {target}")

    def test_task_ids_match_their_dataset(self):
        valid = {}
        for suite in ("HumanEval", "ClassEval"):
            dataset = ROOT / "datasets" / f"{suite}_Cangjie.jsonl"
            with dataset.open(encoding="utf-8") as rows:
                ids = [row["id"] for row in map(json.loads, rows)]
            self.assertTrue(all(type(i) is int and i >= 0 for i in ids), suite)
            self.assertEqual(len(ids), len(set(ids)), suite)
            valid[suite] = set(ids)

        for path in RESULTS.rglob("*.jsonl"):
            suite = next(name for name in valid if name in path.name)
            with path.open(encoding="utf-8") as rows:
                for row in map(json.loads, rows):
                    value = row["task_id"] if "task_id" in row else row["id"]
                    self.assertIs(type(value), int, path.name)
                    self.assertIn(value, valid[suite], path.name)

        reruns = RESULTS / "pass_at_10" / "timeout_rerun_results.json"
        for row in json.loads(reruns.read_text(encoding="utf-8")):
            self.assertIs(type(row["task_id"]), int)
            self.assertIn(row["task_id"], valid[row["dataset"]])

    def test_annotation_paths(self):
        for path in (RESULTS / "error_analysis").glob("*/*.llm_labels.jsonl"):
            with path.open(encoding="utf-8") as labels:
                for line in labels:
                    row = json.loads(line)
                    target = ROOT / row["input_jsonl"]
                    self.assertEqual(target, RESULTS / row["result_path_parts"], path.name)
                    self.assertTrue(target.is_file(), f"{path.name} references {target}")
