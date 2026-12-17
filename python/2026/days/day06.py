from .day import Day
from collections import deque

class Day06(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.connections = self._parse()

    def part1(self):
        corners = {k: v for k, v in self.connections.items() if len(v) == 2}
        edges = {k: v for k, v in self.connections.items() if len(v) == 3}
        middles = {k: v for k, v in self.connections.items() if len(v) == 4}

        # find the center. this is the one spot that is equidistant from all 4 corners
        for m in middles:
            c_dist = {self._dist(m, c) for c in corners}
            if len(c_dist) == 1:
                return m


    def part2(self):
        pass

    def _dist(self, start: int, end: int) -> int:
        visited: dict[int, int] = {}
        work = deque([(start, 0)])
        while work:
            node, dist = work.popleft()
            if node == end:
                return dist
            if node not in visited:
                visited[node] = dist
                for neighbor in self.connections[node]:
                    work.append((neighbor, dist + 1))
        raise KeyError(f"{end} not found")

    def _parse(self) -> dict[int, set[int]]:
        ret = {}
        for line in self.data_lines():
            l, r = line.strip().split('-')
            l = int(l)
            r_list = [int(x) for x in r.split(',')]

            if l not in ret:
                ret[l] = set()
            for r in r_list:
                if r not in ret:
                    ret[r] = set()
                ret[l].add(r)
                ret[r].add(l)

        return ret
