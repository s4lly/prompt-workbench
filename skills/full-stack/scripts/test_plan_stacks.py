"""Tests for plan-stacks. Run: python3 -m unittest discover -s skills/full-stack/scripts -p 'test_*.py'"""
import importlib.machinery
import importlib.util
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_loader = importlib.machinery.SourceFileLoader("plan_stacks", os.path.join(HERE, "plan-stacks"))
_spec = importlib.util.spec_from_loader("plan_stacks", _loader)
ps = importlib.util.module_from_spec(_spec)
_loader.exec_module(ps)

READY = ["ready-for-agent"]


def issue(title, blocked_by=(), state="open", labels=READY):
    return {"title": title, "state": state, "labels": list(labels),
            "blocked_by": [{"number": n, "state": s} for n, s in blocked_by]}


def layers(result):
    return [[l["number"] for l in s["layers"]] for s in result["stacks"]]


class PlanTest(unittest.TestCase):
    def test_branching_graph_becomes_one_linear_stack(self):
        # The google-cloud-inv2 #75-#82 graph.
        issues = {
            75: issue("Land the warm-install hardening"),
            76: issue("Extract the dispatcher"),
            77: issue("Flue Worker route", [(75, "open")]),
            78: issue("swe Worker route", [(75, "open")]),
            79: issue("First browser Run", [(76, "open"), (77, "open")]),
            80: issue("Local-only controls", [(78, "open"), (79, "open")]),
            81: issue("One launch command", [(78, "open"), (79, "open"), (80, "open")]),
            82: issue("Spend guard", [(77, "open"), (78, "open")]),
            85: issue("Independent spike"),
        }
        result = ps.plan(issues, list(issues), "ready-for-agent", "main")
        self.assertEqual(layers(result), [[75, 76, 77, 78, 79, 80, 81, 82], [85]])
        first, single = result["stacks"]
        self.assertEqual(first["kind"], "stack")
        self.assertEqual(single["kind"], "pr")
        self.assertEqual(first["layers"][0]["base"], "main")
        self.assertEqual(first["layers"][1]["base"], first["layers"][0]["branch"])
        self.assertEqual(single["layers"][0]["base"], "main")

    def test_every_layer_sits_above_its_blockers(self):
        issues = {
            3: issue("c", [(1, "open")]),
            1: issue("a", [(2, "open")]),
            2: issue("b"),
        }
        result = ps.plan(issues, [3, 1, 2], "ready-for-agent", "main")
        self.assertEqual(layers(result), [[2, 1, 3]])

    def test_skips_and_propagation(self):
        issues = {
            10: issue("human work", labels=["ready-for-human"]),
            11: issue("needs 10", [(10, "open")]),
            12: issue("needs outside", [(99, "open")]),
            13: issue("closed blocker is fine", [(98, "closed")]),
            14: issue("done", state="closed"),
        }
        result = ps.plan(issues, [10, 11, 12, 13, 14], "ready-for-agent", "main")
        reasons = {s["number"]: s["reason"] for s in result["skipped"]}
        self.assertEqual(reasons[10], "not labelled ready-for-agent")
        self.assertEqual(reasons[11], "blocked by skipped #10")
        self.assertEqual(reasons[12], "blocked by open #99 outside this run")
        self.assertEqual(reasons[14], "already closed")
        self.assertEqual(layers(result), [[13]])

    def test_cycle_is_skipped(self):
        issues = {
            1: issue("a", [(2, "open")]),
            2: issue("b", [(1, "open")]),
            3: issue("c"),
        }
        result = ps.plan(issues, [1, 2, 3], "ready-for-agent", "main")
        self.assertEqual(layers(result), [[3]])
        self.assertEqual({s["number"] for s in result["skipped"]}, {1, 2})

    def test_empty_ready_label_accepts_any_open_ticket(self):
        issues = {1: issue("a", labels=[])}
        result = ps.plan(issues, [1], None, "main")
        self.assertEqual(layers(result), [[1]])

    def test_slug(self):
        self.assertEqual(ps.slug("Local console: first browser Run against Flue"),
                         "local-console-first-browser-run-against")
        self.assertEqual(ps.slug("!!!"), "ticket")


if __name__ == "__main__":
    unittest.main()
