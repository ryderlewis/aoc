from .day import Day


class Day02(Day):
    def part1(self):
        waypoints = self._parse()
        board = 'roygbv'
        # robot starts at 'r', index 0
        curr = 'r'
        dist = 0
        for w in waypoints:
            cindex = board.index(curr)
            nindex = board.index(w)
            if nindex > cindex:
                dist += nindex-cindex
            else:
                dist += nindex-cindex+len(board)
            curr = w
        return dist

    def part2(self):
        waypoints = self._parse()
        waypoint_counts = {}
        for w in waypoints:
            if w in waypoint_counts:
                waypoint_counts[w] += 1
            else:
                waypoint_counts[w] = 1
        board = 'roygbv'
        # robot starts at 'r', index 0
        curr = 'r'
        dist = 0

        while waypoint_counts:
            if curr in waypoint_counts:
                dist += len(board)
            else:
                # find the next best match
                cindex = board.index(curr)
                bindex = cindex - 1
                while (curr := board[bindex]) not in waypoint_counts:
                    bindex -= 1
                dist += len(board) - (cindex - bindex)

            waypoint_counts[curr] -= 1
            if waypoint_counts[curr] == 0:
                del waypoint_counts[curr]

        return dist

    def _parse(self) -> list[str]:
        return [x for x in self.data().strip()]