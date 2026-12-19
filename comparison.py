from bfs import bfs
from dfs import dfs
import time
from typing import Callable, Dict, List


def measure_algorithm(name: str, run_fn: Callable[[], Dict]) -> Dict:
    """Measures execution time in milliseconds using time.perf_counter()."""
    start_time = time.perf_counter()
    result = run_fn()
    elapsed_ms = (time.perf_counter() - start_time) * 1000

    result.setdefault("algorithm", name)
    result["time_ms"] = elapsed_ms
    return result


def build_comparison_table(results: List[Dict]) -> str:
    """Builds a formatted console comparison table for search algorithms."""
    header = (
        f"{'Algorithm':<12} | {'Solved':<8} | {'Steps':<8} | "
        f"{'Expanded Nodes':<15} | {'Visited':<9} | {'Time (ms)':<12}"
    )
    separator = "-" * len(header)
    rows = [header, separator]

    for res in results:
        solved_str = "Yes" if res.get("found") else "No"
        steps_str = str(res.get("steps", 0)) if res.get("found") else "N/A"
        expanded_str = str(res.get("expanded_nodes", 0))
        visited_str = str(res.get("visited_count", "-"))
        time_str = f"{res.get('time_ms', 0.0):.4f}"

        rows.append(
            f"{res.get('algorithm', 'Unknown'):<12} | {solved_str:<8} | {steps_str:<8} | "
            f"{expanded_str:<15} | {visited_str:<9} | {time_str:<12}"
        )

    return "\n".join(rows)


def run_search(a, b, target, algorithm):
    solver = {"BFS": bfs, "DFS": dfs}[algorithm]
    return measure_algorithm(algorithm, lambda: solver(a, b, target))


def compare_algorithms(a, b, target):
    return [run_search(a, b, target, name) for name in ("BFS", "DFS")]
