"""Breadth-first search with a FIFO queue."""
from collections import deque

from problem import INITIAL_STATE, get_successors, is_goal, is_solvable, validate_inputs
from search_result import make_result


def bfs(capacity_a, capacity_b, target):
    if not validate_inputs(capacity_a, capacity_b, target):
        raise ValueError("Use positive integer capacities and a nonnegative integer target.")
    if not is_solvable(capacity_a, capacity_b, target):
        return make_result("BFS", {}, [], 0)

    queue = deque([INITIAL_STATE])
    visited = {INITIAL_STATE}
    parent = {INITIAL_STATE: None}
    expanded = []
    peak = 1

    while queue:
        current = queue.popleft()
        if is_goal(current, target):
            return make_result("BFS", parent, expanded, peak, current)

        expanded.append(current)
        for next_state, action in get_successors(current, capacity_a, capacity_b):
            if next_state not in visited:
                visited.add(next_state)
                parent[next_state] = (current, action)
                queue.append(next_state)
        peak = max(peak, len(queue))

    return make_result("BFS", parent, expanded, peak)
