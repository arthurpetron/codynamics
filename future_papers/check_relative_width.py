"""Check the four-bit counterexample to semantic relative completeness.

Run with Python 3: python3 check_relative_width.py
Only standard-library modules are needed. A predicate is a set of states.
Its width is the least w for which it is a union of cylinders fixing at
most w coordinates, with cylinders interpreted relative to the universe.
"""

from itertools import combinations, product


def all_predicates(points):
    for size in range(len(points) + 1):
        for chosen in combinations(points, size):
            yield frozenset(chosen)


def cylinders_by_width(points):
    """Enumerate all distinct cylinder extensions at each coordinate width."""
    dimension = len(points[0])
    result = []
    for width in range(dimension + 1):
        cylinders = set()
        for coordinates in combinations(range(dimension), width):
            for values in product((0, 1), repeat=width):
                cylinders.add(frozenset(
                    state for state in points
                    if tuple(state[i] for i in coordinates) == values
                ))
        result.append(cylinders)
    return result


def minimum_width(predicate, cylinders):
    covered = set()
    for width, level in enumerate(cylinders):
        for cylinder in level:
            if cylinder <= predicate:
                covered.update(cylinder)
        if covered == predicate:
            return width
    raise ValueError("Predicate includes a point outside the universe")


def regress(predicate, points, step):
    return frozenset(s for s in points if s in predicate or step(s) in predicate)


def write_a(s):
    a, b, c, z = s
    return (a | (b & c), b, c, z)


def write_a_using_z(s):
    a, b, c, z = s
    return (a | z, b, c, z)


def certificate_check():
    base = list(product((0, 1), repeat=3))
    reachable = [(a, b, c, b & c) for a, b, c in base]
    full = list(product((0, 1), repeat=4))
    local_cylinders = cylinders_by_width(base)
    reachable_cylinders = cylinders_by_width(reachable)

    # Three independently optional preparation events generate exactly Sigma.
    prepare = [
        lambda s: (1, s[1], s[2], s[3]),
        lambda s: (s[0], 1, s[2], s[2]),
        lambda s: (s[0], s[1], 1, s[1]),
    ]
    states = {(0, 0, 0, 0)}
    for step in prepare:
        states |= {step(s) for s in states}
    assert states == set(reachable)
    assert all(step(s) in states for step in prepare + [write_a] for s in states)
    assert all(write_a(s) == write_a_using_z(s) for s in states)

    # Calibration control: decoupling the recorded sensor from b AND c
    # distinguishes the two update laws.
    disagreement = [s for s in full if write_a(s) != write_a_using_z(s)]
    assert (0, 1, 1, 0) in disagreement

    local_goal = frozenset((a, b, c) for a, b, c in base if a or (b and c))
    goal = frozenset(s for s in states if s[0])
    regressed_goal = regress(goal, reachable, write_a)
    local_width = minimum_width(local_goal, local_cylinders)
    relative_width = minimum_width(regressed_goal, reachable_cylinders)
    assert (local_width, relative_width) == (2, 1)

    predicates = list(all_predicates(reachable))
    widths = {p: minimum_width(p, reachable_cylinders) for p in predicates}
    violations = [p for p in predicates if widths[regress(p, reachable, write_a)] > widths[p]]
    assert len(predicates) == 256 and not violations
    print(f"Reachable states: {len(states)} of {len(full)}")
    print(f"Regressed goal 'a = 1': footprint width {local_width}, reachable-state width {relative_width}")
    print(f"Predicates checked: {len(predicates)}. Width increases: {len(violations)}")
    print(f"Full-cube control: the two updates disagree at {len(disagreement)} of {len(full)} states")


if __name__ == "__main__":
    certificate_check()
