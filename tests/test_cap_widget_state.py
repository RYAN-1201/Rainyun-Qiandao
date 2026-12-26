"""Unit tests for Cap widget state classification used by daily check-in."""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from rainyun import classify_cap_widget_state, summarize_cap_widgets


class CapWidgetStateTests(unittest.TestCase):
    def test_absent_when_missing(self):
        self.assertEqual(classify_cap_widget_state(None), "absent")
        self.assertEqual(classify_cap_widget_state({}), "absent")

    def test_solved_by_token_or_done_state(self):
        self.assertEqual(
            classify_cap_widget_state({"present": True, "token_present": True, "label": "正在验证..."}),
            "solved",
        )
        self.assertEqual(
            classify_cap_widget_state({"present": True, "state": "done", "label": "完成验证"}),
            "solved",
        )

    def test_failed_and_ready_labels(self):
        self.assertEqual(
            classify_cap_widget_state({"present": True, "label": "出错了 重试", "state": "error"}),
            "failed",
        )
        self.assertEqual(
            classify_cap_widget_state({"present": True, "label": "点击验证", "has_trigger": True}),
            "ready",
        )
        self.assertEqual(
            classify_cap_widget_state({"present": True, "label": "确认你是真人", "has_trigger": True}),
            "ready",
        )
        self.assertEqual(
            classify_cap_widget_state({"present": True, "label": "正在验证...", "state": "verifying"}),
            "solving",
        )

    def test_solving_and_pending(self):
        self.assertEqual(
            classify_cap_widget_state({"present": True, "label": "正在验证...", "disabled": True}),
            "solving",
        )
        self.assertEqual(
            classify_cap_widget_state({"present": True, "label": "", "disabled": True, "has_trigger": True}),
            "pending",
        )

    def test_summary_prefers_failed_over_ready(self):
        summary = summarize_cap_widgets([
            {"kind": "ready", "label": "点击验证"},
            {"kind": "failed", "label": "重试"},
        ])
        self.assertTrue(summary.startswith("failed:"))


if __name__ == "__main__":
    unittest.main()
