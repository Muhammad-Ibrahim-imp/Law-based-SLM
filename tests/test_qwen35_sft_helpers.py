import ast
import hashlib
import json
from pathlib import Path
import unittest


SOURCE = Path(__file__).parents[1] / "scripts" / "modal_qwen35_sft.py"
tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
helpers = [node for node in tree.body if isinstance(node, ast.FunctionDef)
           and node.name in {"_case_batches", "_prefix_hash", "_matches_resume_config"}]
namespace = {"CASE_MILESTONES": (25, 100, 250, 500, 750, 1000),
             "hashlib": hashlib, "json": json}
exec(compile(ast.Module(body=helpers, type_ignores=[]), str(SOURCE), "exec"), namespace)


class Qwen35SftHelperTests(unittest.TestCase):
    def test_batches_hit_milestones_without_skipping_cases(self):
        for batch_size in (8, 4):
            batches = list(namespace["_case_batches"](0, 1000, batch_size))
            starts_and_ends = [end for _, end in batches]
            trained = [case for start, end in batches for case in range(start, end)]
            self.assertTrue(set(namespace["CASE_MILESTONES"]).issubset(starts_and_ends))
            self.assertEqual(trained, list(range(1000)))

    def test_old_resume_schedule_accepts_only_the_added_boundary(self):
        current = {"milestones_cases": list(namespace["CASE_MILESTONES"]), "seed": 42}
        saved = {"milestones_cases": [25, 100, 250, 500, 1000], "seed": 42}
        self.assertTrue(namespace["_matches_resume_config"](saved, current))
        self.assertFalse(namespace["_matches_resume_config"](dict(saved, seed=7), current))

    def test_resume_prefix_is_stable_when_cases_are_appended(self):
        cases = [{"case_id": str(index), "conversations": []} for index in range(30)]
        initial = namespace["_prefix_hash"](cases, 25)
        cases.extend({"case_id": str(index), "conversations": []} for index in range(30, 100))
        self.assertEqual(initial, namespace["_prefix_hash"](cases, 25))
        cases[24] = {"case_id": "changed", "conversations": []}
        self.assertNotEqual(initial, namespace["_prefix_hash"](cases, 25))


if __name__ == "__main__":
    unittest.main()
