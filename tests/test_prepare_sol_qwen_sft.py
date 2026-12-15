import json
import unittest

from scripts.prepare_sol_qwen_sft import _append_serialized, _append_with_cap


class PrepareSolQwenSftTests(unittest.TestCase):
    def test_new_cases_keep_the_frozen_prefix_unchanged(self):
        frozen = ['{"case_id":"old","conversations":[]}\n']
        appended = [{"case_id": "new", "conversations": []}]
        output = _append_serialized(frozen, appended, lambda row: json.dumps(row) + "\n")

        self.assertTrue(output.startswith(frozen[0]))
        self.assertEqual([json.loads(line)["case_id"] for line in output.splitlines()], ["old", "new"])

    def test_append_respects_total_case_cap_including_frozen_prefix(self):
        additions = []
        for index in range(700):
            accepted = _append_with_cap(additions, frozen_count=335,
                                        row={"case_id": str(index)}, max_cases=1000)
        self.assertFalse(accepted)
        self.assertEqual(len(additions), 665)
        self.assertLessEqual(335 + len(additions), 1000)


if __name__ == "__main__":
    unittest.main()
