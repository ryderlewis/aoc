from .day import Day
from itertools import permutations

class City:
    def __init__(self, name: str):
        self.name = name
        self.connections: dict["City", int] = {}

    def add_connection(self, city: "City", distance: int) -> None:
        self.connections[city] = distance
        city.connections[self] = distance

    def __str__(self) -> str:
        distances = [f"{other.name}:{other_d}" for other, other_d in self.connections.items()]
        dist_str = ", ".join(distances)
        return f"City(name={self.name}, distances=[{dist_str}])"


class Day09(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        distances = self.distances()
        for name, city in distances.items():
            print(f"{name}: {city}")

        # this is a traveling salesman problem. I think brute force is the only solution.
        # try traversing all possible paths between cities, starting at all possible
        # cities (except maybe one, since if it's the beginning city in the optimal solution
        # it would also be the ending city in the reverse direction)?
        shortest = None
        all_cities = list(distances.values())
        for p in permutations(all_cities):
            curr_city = p[0]
            dist = 0
            for next_city in p[1:]:
                dist += curr_city.connections[next_city]
                curr_city = next_city
            if shortest is None or dist < shortest:
                shortest = dist
        return str(shortest)

    def part2(self) -> str:
        distances = self.distances()
        for name, city in distances.items():
            print(f"{name}: {city}")

        # this is a traveling salesman problem. I think brute force is the only solution.
        # try traversing all possible paths between cities, starting at all possible
        # cities (except maybe one, since if it's the beginning city in the optimal solution
        # it would also be the ending city in the reverse direction)?
        longest = None
        all_cities = list(distances.values())
        for p in permutations(all_cities):
            curr_city = p[0]
            dist = 0
            for next_city in p[1:]:
                dist += curr_city.connections[next_city]
                curr_city = next_city
            if longest is None or dist > longest:
                longest = dist
        return str(longest)

    def distances(self) -> dict[str, City]:
        cities: dict[str, City] = {}
        for line in self.data_lines():
            city1, rest = line.split(' to ')
            city2, dist = rest.split(' = ')
            city1 = cities.setdefault(city1, City(city1))
            city2 = cities.setdefault(city2, City(city2))
            dist = int(dist)
            city1.add_connection(city2, dist)
        return cities