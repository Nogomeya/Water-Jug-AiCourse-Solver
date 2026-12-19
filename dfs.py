"""Depth-first search with a LIFO stack."""
from problem import INITIAL_STATE, get_successors, is_goal, is_solvable, validate_inputs
from search_result import make_result


def dfs(capacity_a, capacity_b, target):
    if not validate_inputs(capacity_a, capacity_b, target):
        raise ValueError("Use positive integer capacities and a nonnegative integer target.")
    if not is_solvable(capacity_a, capacity_b, target):
        return make_result("DFS", {}, [], 0)

    stack = [INITIAL_STATE]
    visited = {INITIAL_STATE}
    parent = {INITIAL_STATE: None}
    expanded = []
    peak = 1

    while stack:
        current = stack.pop()
        if is_goal(current, target):
            return make_result("DFS", parent, expanded, peak, current)

        expanded.append(current)
        successors = get_successors(current, capacity_a, capacity_b)
        # Push in reverse so the first legal action is explored first.
        for next_state, action in reversed(successors):
            if next_state not in visited:
                visited.add(next_state)
                parent[next_state] = (current, action)
                stack.append(next_state)
        peak = max(peak, len(stack))

    return make_result("DFS", parent, expanded, peak)
