from typing import Dict, List


def print_solution_steps(result: Dict) -> None:
    """Prints solution steps and metrics, or handles unsolvable/no-solution cases."""
    algo = result.get("algorithm", "Algorithm")
    print(f"\n=== {algo} Result ===")

    if not result.get("found"):
        print("No solution found.")
        print(f"Expanded Nodes: {result.get('expanded_nodes', 0)}")
        print(f"Visited States: {result.get('visited_count', 0)}")
        print(f"Execution Time: {result.get('time_ms', 0.0):.4f} ms")
        return

    path = result.get("path", [])
    actions = result.get("actions", [])

    print(f"Solution Found in {result.get('steps', len(actions))} steps:")
    print(f"  Step 0: Start -> {path[0]}")

    for i, action in enumerate(actions, start=1):
        print(f"  Step {i}: {action} -> {path[i]}")

    print(f"Expanded Nodes: {result.get('expanded_nodes', 0)}")
    print(f"Visited States: {result.get('visited_count', 0)}")
    print(f"Execution Time: {result.get('time_ms', 0.0):.4f} ms")


def print_comparison(table_str: str) -> None:
    """Prints the formatted comparison table."""
    print("\n=== Performance Comparison ===")
    print(table_str)
    print()


def print_full_report(results: List[Dict], table_str: str) -> None:
    """Prints steps for each algorithm followed by the comparison table."""
    for res in results:
        print_solution_steps(res)
    print_comparison(table_str)


def run_console(values=None):
    from comparison import compare_algorithms, build_comparison_table
    if values is None:
        values = [input(prompt) for prompt in ("Jug A capacity: ", "Jug B capacity: ", "Target: ")]
    try:
        a, b, target = map(int, values)
        results = compare_algorithms(a, b, target)
    except ValueError:
        print("Invalid input. Use two positive integer capacities and a nonnegative integer target.")
        return 1
    print(f"Jug A = {a} L, Jug B = {b} L, Target = {target} L")
    print_full_report(results, build_comparison_table(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(run_console())
