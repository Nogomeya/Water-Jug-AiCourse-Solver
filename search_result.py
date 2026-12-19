"""Shared path reconstruction and counting conventions."""
from problem import INITIAL_STATE


def make_result(name, parent, expanded, peak, goal=None):
    # The parent map contains every distinct state added to the frontier.
    path, actions = [], []
    if goal is not None:
        current = goal
        path.append(current)
        while current != INITIAL_STATE:
            current, action = parent[current]
            path.append(current)
            actions.append(action)
        path.reverse()
        actions.reverse()

    return {
        "algorithm": name,
        "found": goal is not None,
        "path": path,
        "actions": actions,
        "steps": len(actions),
        "expanded_nodes": len(expanded),
        "expanded_order": expanded,
        "visited_count": len(parent),
        "max_frontier": peak,
        "goal_state": goal,
    }
