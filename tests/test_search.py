import unittest
from bfs import bfs
from dfs import dfs
from problem import get_successors
from comparison import compare_algorithms, build_comparison_table


class WaterJugTests(unittest.TestCase):
    def test_all_six_actions(self):
        moves = get_successors((3, 1), 4, 3)
        self.assertEqual([s for s, action in moves],
                         [(4, 1), (3, 3), (0, 1), (3, 0), (1, 3), (4, 0)])

    def test_example(self):
        results = compare_algorithms(4, 3, 2)
        self.assertEqual([r["steps"] for r in results], [4, 6])
        self.assertEqual([r["expanded_nodes"] for r in results], [9, 7])
        self.assertIn("Time (ms)", build_comparison_table(results))

    def test_zero_and_impossible(self):
        for solve in (bfs, dfs):
            self.assertEqual(solve(4, 3, 0)["path"], [(0, 0)])
            self.assertEqual(solve(4, 3, 0)["expanded_nodes"], 0)
            for args in [(2, 4, 3), (4, 3, 7)]:
                self.assertFalse(solve(*args)["found"])

    def test_invalid(self):
        for solve in (bfs, dfs):
            for args in [(0, 2, 1), (-1, 3, 0), (2, 3, -1), (2, 3, 1.5)]:
                self.assertRaises(ValueError, solve, *args)

    def test_small_puzzles(self):
        # Build reference distances level by level without the GCD shortcut.
        for a in range(1, 11):
            for b in range(1, 11):
                distances = {}
                layer = {(0, 0)}
                seen = set()
                depth = 0
                while layer:
                    seen.update(layer)
                    following = set()
                    for state in layer:
                        for amount in state:
                            distances.setdefault(amount, depth)
                        following.update(s for s, _ in get_successors(state, a, b))
                    layer = following - seen
                    depth += 1
                for target in range(12):
                    for solve in (bfs, dfs):
                        r = solve(a, b, target)
                        self.assertEqual(r["found"], target in distances)
                        self.assertEqual(r["expanded_nodes"], len(set(r["expanded_order"])))
                        if not r["found"]:
                            self.assertEqual(r["path"], [])
                            continue
                        path = r["path"]
                        self.assertEqual(path[0], (0, 0))
                        self.assertIn(target, path[-1])
                        self.assertNotIn(path[-1], r["expanded_order"])
                        self.assertEqual(len(path), r["steps"] + 1)
                        if solve is bfs:
                            self.assertEqual(r["steps"], distances[target])
                        for i, action in enumerate(r["actions"]):
                            self.assertIn((path[i+1], action), get_successors(path[i], a, b))


if __name__ == "__main__":
    unittest.main()
