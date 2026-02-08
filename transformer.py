# transformer.py


import operator
import lark


MATH_OPERATOR_MAP = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.floordiv,
    "%": operator.mod,
}

FILTER_OPERATOR_MAP = {
    "DL": lambda dice, n: dice.drop(n, "L"),
    "DH": lambda dice, n: dice.drop(n, "H"),
    "KL": lambda dice, n: dice.keep(n, "L"),
    "KH": lambda dice, n: dice.keep(n, "H"),
}


class TreeToDice(lark.Transformer):
    """"""

    def __init__(self, dice_handler):
        self.handler = dice_handler

    def expression(self, items):
        try:
            e, op, term = items
        except ValueError:
            (e,) = items
            return e
        else:
            return op(e, term)

    def term(self, items):
        t, op, factor = items
        return op(t, factor)

    def factor(self, f):
        (f,) = f
        return int(f)  # Convert any dice rolls to math

    def filter(self, items):
        dice, op, n = items
        return op(dice, n)

    def roll(self, items):
        n_dice, op, n_sides = items
        return op(n_dice, n_sides)

    def value(self, v):
        (v,) = v
        return v

    def paren(self, items):
        sign, expression = items
        return sign * expression

    def ADD_OP(self, op):
        return MATH_OPERATOR_MAP[op]

    def MUL_OP(self, op):
        return MATH_OPERATOR_MAP[op]

    def FILTER_OP(self, op):
        return FILTER_OPERATOR_MAP[op.upper()]

    def DICE_OP(self, op):
        assert op.lower() == "d"
        return self.handler

    def INTEGER(self, x):
        return int(x)

    def SIGN(self, s):
        assert s in ("-", "+")
        return -1 if s == "-" else +1


if __name__ == "__main__":

    try:
        import readline
    except ModuleNotFoundError:
        print("no readline available for transformer test", end="\n\n")
    else:
        print("found readline to use for transformer test:", repr(readline),
              sep="\n ", end="\n\n")

    from larkparser import construct_parser
    from randomroll import RandomRoll

    dice_parser = construct_parser()
    transformer = TreeToDice(dice_handler=RandomRoll)

    while True:

        line = input("test] ")
        if line.strip() == "q":
            print("quit", end="\n\n")
            break

        tree = dice_parser.parse(line)
        dice = transformer.transform(tree)

        try:
            print(dice.pretty())
        except AttributeError:
            print(dice, end="\n\n")
