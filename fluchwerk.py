"""Build-time pattern bank for the two native 3×3 castle seals."""
from collections import deque


def cross(cell):
    row, col = divmod(cell, 3)
    return sum(1 << other for other in range(9)
               if abs(row - other // 3) + abs(col - other % 3) <= 1)


CROSSES = tuple(cross(cell) for cell in range(9))


def solutions():
    """Breadth-first from all gold (zero); retain a shortest click mask."""
    masks = {0: 0}
    pending = deque([0])
    while pending:
        state = pending.popleft()
        for cell, toggle in enumerate(CROSSES):
            neighbor = state ^ toggle
            if neighbor not in masks:
                masks[neighbor] = masks[state] ^ (1 << cell)
                pending.append(neighbor)
    assert len(masks) == 512
    return tuple(masks[state] for state in range(512))


SOLUTIONS = solutions()
# The two human seats use the same distribution, independent of color.
RANGES = ((1, 2), (2, 3), (3, 4), (4, 5), (2, 3))
BANKS = tuple(tuple(state for state, mask in enumerate(SOLUTIONS)
                    if low <= mask.bit_count() <= high)
              for low, high in RANGES)
