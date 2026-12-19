"""Water jug rules shared by both search algorithms."""
from math import gcd

INITIAL_STATE = (0, 0)


def validate_inputs(capacity_a, capacity_b, target):
    values = (capacity_a, capacity_b, target)
    return (all(type(value) is int for value in values)
            and capacity_a > 0 and capacity_b > 0 and target >= 0)


def is_solvable(capacity_a, capacity_b, target):
    """A valid target must fit in one jug and be a multiple of the GCD."""
    return (validate_inputs(capacity_a, capacity_b, target)
            and target <= max(capacity_a, capacity_b)
            and target % gcd(capacity_a, capacity_b) == 0)


def is_goal(state, target):
    a, b = state
    return a == target or b == target


def get_successors(state, capacity_a, capacity_b):
    """Return (next_state, action) pairs, skipping moves that change nothing."""
    a, b = state
    if not (0 <= a <= capacity_a and 0 <= b <= capacity_b):
        raise ValueError("Water amount outside jug capacity")

    # Stop pouring when the source is empty or the destination is full.
    to_b = min(a, capacity_b - b)
    to_a = min(b, capacity_a - a)

    moves = [
        ((capacity_a, b), "Fill Jug A"),
        ((a, capacity_b), "Fill Jug B"),
        ((0, b), "Empty Jug A"),
        ((a, 0), "Empty Jug B"),
        ((a - to_b, b + to_b), "Pour A into B"),
        ((a + to_a, b - to_a), "Pour B into A"),
    ]
    return [(new_state, action) for new_state, action in moves
            if new_state != state]
