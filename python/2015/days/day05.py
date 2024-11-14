from .day import Day


class Day05(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @staticmethod
    def is_nice(s: str) -> bool:
        if any(n in s for n in ('ab', 'cd', 'pq', 'xy')):
            return False
        vowel_count = 0
        twice_count = 0
        last_c = None
        for c in s:
            if c in 'aeiou':
                vowel_count += 1
            if c == last_c:
                twice_count += 1
            last_c = c
        return vowel_count >= 3 and twice_count >= 1

    def part1(self) -> str:
        return str(sum(1 for s in self.data_lines() if self.is_nice(s)))

    @staticmethod
    def is_nice2(s: str) -> bool:
        # look for pairs
        has_pair = False
        has_double = False
        for i in range(len(s)):
            for j in range(i+2, len(s)):
                if s[i:i+2] == s[j:j+2] and len(s[i:i+2]) == 2:
                    has_pair = True
                if s[i] == s[i+2]:
                    has_double = True
        return has_pair and has_double

    def part2(self) -> str:
        return str(sum(1 for s in self.data_lines() if self.is_nice2(s)))

if __name__ == '__main__':
    assert Day05.is_nice('ugknbfddgicrmopn') is True
    assert Day05.is_nice('aaa') is True
    assert Day05.is_nice('jchzalrnumimnmhp') is False
    assert Day05.is_nice('haegwjzuvuyypxyu') is False
    assert Day05.is_nice('dvszwmarrgswjxmb') is False

    assert Day05.is_nice2('qjhvhtzxzqqjkmpb') is True
    assert Day05.is_nice2('xxyxx') is True
    assert Day05.is_nice2('uurcxstgmygtbstg') is False
    assert Day05.is_nice2('ieodomkazucvgmuy') is False
