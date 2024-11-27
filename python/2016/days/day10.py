from .day import Day
from enum import Enum
from dataclasses import dataclass


class SendTo(Enum):
    BOT = "bot"
    OUTPUT = "output"


@dataclass(frozen=True)
class Action:
    send_to: SendTo
    num: int


class Bot:
    def __init__(
        self,
        number: int,
        low_action: Action | None = None,
        high_action: Action | None = None,
    ):
        self.number = number
        self.low_action = low_action
        self.high_action = high_action
        self.chips: set[int] = set()

    def set_low_action(self, low_action: Action | None) -> None:
        self.low_action = low_action

    def set_high_action(self, high_action: Action | None) -> None:
        self.high_action = high_action

    def give_chip(self, chip: int) -> None:
        self.chips.add(chip)

    def has_actions(self) -> bool:
        return len(self.chips) == 2

    def actions(self) -> tuple[tuple[Action, int], tuple[Action, int]] | None:
        if not self.has_actions():
            return None
        low_chip, high_chip = sorted(self.chips)
        self.chips.clear()
        return (self.low_action, low_chip), (self.high_action, high_chip)


class Day10(Day):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def part1(self) -> str:
        bots = self.parse()
        while True:
            for bot in bots.values():
                if bot.chips == {17, 61}:
                    return str(bot.number)
                elif bot.has_actions():
                    (low_action, low_chip), (high_action, high_chip) = bot.actions()
                    if low_action.send_to == SendTo.BOT:
                        bots[low_action.num].give_chip(low_chip)
                    if high_action.send_to == SendTo.BOT:
                        bots[high_action.num].give_chip(high_chip)

    def part2(self) -> str:
        bots = self.parse()
        outputs = {}
        while not all(i in outputs for i in range(3)):
            for bot in bots.values():
                if bot.has_actions():
                    (low_action, low_chip), (high_action, high_chip) = bot.actions()

                    if low_action.send_to == SendTo.BOT:
                        bots[low_action.num].give_chip(low_chip)
                    elif low_action.send_to == SendTo.OUTPUT:
                        assert low_action.num not in outputs
                        outputs[low_action.num] = low_chip

                    if high_action.send_to == SendTo.BOT:
                        bots[high_action.num].give_chip(high_chip)
                    elif high_action.send_to == SendTo.OUTPUT:
                        assert high_action.num not in outputs
                        outputs[high_action.num] = high_chip
        return str(outputs[0]*outputs[1]*outputs[2])

    def parse(self) -> dict[int, Bot]:
        ret = {}
        for line in self.data_lines():
            words = line.split()
            if words[0] == 'bot' and words[2] == 'gives':
                # bot 171 gives low to bot 4 and high to bot 84
                bot_num = int(words[1])
                low_type = SendTo(words[5])
                low_num = int(words[6])
                high_type = SendTo(words[10])
                high_num = int(words[11])
                bot = ret.setdefault(bot_num, Bot(bot_num))
                bot.set_low_action(Action(low_type, low_num))
                bot.set_high_action(Action(high_type, high_num))
            elif words[0] == 'value' and words[2] == 'goes' and words[4] == 'bot':
                # value 23 goes to bot 8
                num = int(words[1])
                bot_num = int(words[5])
                bot = ret.setdefault(bot_num, Bot(bot_num))
                bot.give_chip(num)
        return ret