from .day import Day
from collections import defaultdict


class Machine:
    def __init__(self, lines: list[str]):
        self.remaps = defaultdict(list)
        self.medicine: str = ""
        for line in lines:
            if " => " in line:
                start, end = line.split(" => ")
                self.remaps[start].append(end)
            elif line:
                self.medicine = line

    def calibration(self) -> int:
        return len(self.mutations(self.medicine))

    def mutations(self, molecule: str) -> set[str]:
        transforms = set()
        i = 0
        while i < len(molecule):
            if (k := molecule[i:i+1]) in self.remaps:
                for v in self.remaps[k]:
                    transforms.add(molecule[:i] + v + molecule[i+1:])
                i += 1
            elif (k := molecule[i:i+2]) in self.remaps:
                for v in self.remaps[k]:
                    transforms.add(molecule[:i] + v + molecule[i+2:])
                i += 2
            else:
                i += 1
        return transforms

    def steps_to_make_medicine(self) -> int:
        molecules = [('e', 0)]
        seen = set()
        max_steps = 0
        while molecules:
            molecule, steps = molecules.pop()
            if steps > max_steps or len(seen) % 1000 == 0:
                max_steps = max(steps, max_steps)
                print(f"{steps=}, {len(seen)=}")
            if molecule == self.medicine:
                return steps
            for mutation in self.mutations(molecule):
                if len(mutation) <= len(self.medicine) and mutation not in seen:
                    seen.add(mutation)
                    molecules.append((mutation, steps + 1))
        return -1

class Day19(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        machine = Machine(self.data_lines())
        return str(machine.calibration())

    def part2(self) -> str:
        machine = Machine(self.data_lines())
        return str(machine.steps_to_make_medicine())
