from .day import Day


def count(sizes: tuple[int, ...], remaining: int) -> int:
    """
    count assumes sizes is sorted in decreasing order.
    """
    if remaining == 0:
        return 1
    elif remaining < 0 or len(sizes) == 0:
        return 0
    # count with me and without me
    return count(sizes[1:], remaining - sizes[0]) + count(sizes[1:], remaining)


def count2(sizes: tuple[int, ...], remaining: int, containers_remaining: int) -> int:
    """
    count assumes sizes is sorted in decreasing order.
    """
    if remaining == 0 and containers_remaining == 0:
        return 1
    elif remaining < 0 or containers_remaining < 0 or len(sizes) == 0:
        return 0
    # count with me and without me
    return count2(sizes[1:], remaining - sizes[0], containers_remaining - 1) + count2(sizes[1:], remaining, containers_remaining)


class Day17(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> int:
        sizes = tuple(sorted(map(int, self.data_lines()), reverse=True))
        return count(sizes, 150)

    def part2(self) -> int:
        sizes = tuple(sorted(map(int, self.data_lines()), reverse=True))
        for i in range(len(sizes)):
            if (c := count2(sizes, 150, i)) > 0:
                return c
