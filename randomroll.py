# randomroll.py


import random

DROP_KEEP_MAP = {
    "H": "L",
    "L": "H",
}

KEEP_MINMAX_MAP = {
    "H": min,
    "L": max,
}


class RandomRoll:

    def __init__(self, n_dice, n_sides, reporting=True):
        """Create a new random dice roll object.

        The object represents n_dice identical copies of a die with n_sides
        sides. Note that n_dice must be non-negative and n_sides must be
        positive. If n_dice is set to None, it defaults to 1. The random
        result is generated as soon as the object is initialized. With
        reporting=True set (the default), that result will be printed to the
        console during initialization.
        """
        n_dice = 1 if n_dice is None else n_dice

        if n_dice < 0:
            raise ValueError(f"cannot roll a set of negative {-n_dice} dice")
        if n_sides < 1:
            raise ValueError(f"cannot roll dice having {n_sides} sides")

        self._n_dice, self._n_sides = n_dice, n_sides
        self._reporting = reporting

        self._generate_roll()
        self._report()

    def _generate_roll(self):
        self._roll = [
            random.randint(1, self._n_sides)
            for i in range(self._n_dice)
        ]

    def _report(self):
        if not self._reporting:
            return
        print("  ", str(self), sep="")

    def __str__(self):
        dice_prefix = f"{self._n_dice}d{self._n_sides}"
        roll_string = ' '.join(str(x) for x in self._roll)
        return f"{dice_prefix}: [ {roll_string} ]"

    def __repr__(self):
        args = f"{self._n_dice}, {self._n_sides}, reporting={self._reporting}"
        return f"RandomRoll({args})"

    def drop(self, n_drop, high_low):
        """Drop the highest or lowest values from the roll.

        If n_drop is zero or less, the roll is left unchanged. If n_drop is
        greater than or equal to the number of remaining dice, then all dice
        are discarded. If n_drop is set to None, then one die is dropped. The
        flag high_low should be set to either 'H' or 'L' (case insensitive).
        """
        n_drop = 1 if n_drop is None else n_drop
        n_keep = len(self._roll) - n_drop
        return self.keep(n_keep, DROP_KEEP_MAP[high_low.upper()])

    def keep(self, n_keep, high_low):
        """Keep the highest or lowest values from the roll.

        If n_keep is zero or less, then all dice are discarded. If n_keep is
        greater than or equal to the number of remaining dice, then the roll
        is left unchanged. If n_keep is set to None, then one die is kept. The
        flag high_low should be set to either 'H' or 'L' (case insensitive).
        """
        n_keep = 1 if n_keep is None else n_keep
        discard = KEEP_MINMAX_MAP[high_low.upper()]
        while len(self._roll) > max(n_keep, 0):
            self._roll.remove(discard(self._roll))
        return self

    def total(self):
        return sum(self._roll)

    def __int__(self):
        return self.total()
