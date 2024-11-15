from .day import Day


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
        for name, city in self.distances().items():
            print(f"{name}: {city}")
        return ""

    def part2(self) -> str:
        pass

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