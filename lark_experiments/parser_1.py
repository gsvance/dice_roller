
try:
    import readline
except ModuleNotFoundError:
    print("readline module unavailable")
else:
    print("using readline module:", repr(readline), sep="\n ")

from random import randint

from lark import Lark, Transformer

GRAMMAR_FILE = 'dice_grammar_1.lark'

with open(GRAMMAR_FILE, 'r') as gf:
    grammar = gf.read()


class TreeToMath(Transformer):

    def expression(self, terms_and_ops):
        return " ".join(terms_and_ops)

    def term(self, factors_and_ops):
        if len(factors_and_ops) > 1:
            return "(" + "".join(factors_and_ops) + ")"
        else:
            return "".join(factors_and_ops)

    def factor(self, piece):
        (p,) = piece
        return str(piece)

    def roll(self, items):
        A, d, B = items[:3]
        drop_keep = items[3:]
        if A is None:
            A = 1
        out = "(" + str(A) + str(d).lower() + str(B) + ")"
        for dk in drop_keep:
            out = "(" + out + str(dk) + ")"
        return out

    def drop(self, op_and_value):
        op, value = op_and_value
        if value is None:
            value = 1
        return str(op).lower() + str(value)

    def keep(self, op_and_value):
        op, value = op_and_value
        if value is None:
            value = 1
        return str(op).lower() + str(value)

    def integer(self, sign_and_number):
        s, n = sign_and_number
        if s is None:
            return str(n)
        else:
            return "(" + str(s) + str(n) + ")"

    def paren(self, sign_and_expression):
        s, e = sign_and_expression
        out = str(e)
        if out[0] + out[-1] != "()":
            out = "(" + out + ")"
        if s is None:
            return out
        else:
            return "(" + str(s) + out + ")"


class Roll:

    def __init__(self, n_dice, n_sides):
        assert n_dice >= 0, "cannot roll a negative number of dice"
        assert n_sides >= 1, "die must have a positive number of sides"
        self.roll = [randint(1, n_sides) for _ in range(n_dice)]
        r = ' '.join(str(x) for x in self.roll)
        print(f" {n_dice}d{n_sides}: [{r}]")

    def drop(self, n, hl):
        assert n >= 0, "cannot drop a negative number of values"
        if hl.upper() == "H":
            m = max
        elif hl.upper() == "L":
            m = min
        else:
            assert False, "must drop either high or low values"
        i = 0
        while i < n and bool(self.roll):
            self.roll.remove(m(self.roll))
            i += 1

    def keep(self, n, hl):
        assert n >= 0, "cannot keep a negative number of values"
        if hl.upper() == "H":
            m = min
        elif hl.upper() == "L":
            m = max
        else:
            assert False, "must keep either high or low values"
        while len(self.roll) > n:
            self.roll.remove(m(self.roll))

    def __str__(self):
        return str(+self)

    def __add__(self, other):
        return (+self) + other

    def __radd__(self, other):
        return other + (+self)

    def __sub__(self, other):
        return (+self) - other

    def __rsub__(self, other):
        return other + (-self)

    def __mul__(self, other):
        return (+self) * other

    def __rmul__(self, other):
        return other * (+self)

    def __floordiv__(self, other):
        return (+self) // other

    def __rfloordiv__(self, other):
        return other // (+self)

    def __mod__(self, other):
        return (+self) % other

    def __rmod__(self, other):
        return other % (+self)

    def __pos__(self):
        return sum(self.roll)

    def __neg__(self):
        return -(+self)


class TreeToRolls(Transformer):

    def expression(self, terms_and_ops):
        esum = +(terms_and_ops[0])
        i = 1
        while i < len(terms_and_ops):
            op = terms_and_ops[i]
            i += 1
            term = +(terms_and_ops[i])
            i += 1
            if op == "+":
                esum += term
            else:  # op == "-"
                esum -= term
        return esum

    def term(self, factors_and_ops):
        product = +(factors_and_ops[0])
        i = 1
        while i < len(factors_and_ops):
            op = factors_and_ops[i]
            i += 1
            factor = +(factors_and_ops[i])
            i += 1
            if op == "*":
                product *= factor
            elif op == "/":
                product //= factor
            else:  # op == "%"
                product %= factor
        return product

    def factor(self, item):
        return item

    def roll(self, roll_items):
        dice, d, sides = roll_items[:3]
        drops_and_keeps = roll_items[3:]
        if dice is None:
            dice = 1
        r = Roll(+dice, +sides)
        for drop_or_keep in drops_and_keeps:
            n, dk, hl = drop_or_keep
            if dk.upper() == "D":
                r.drop(+n, hl)
            else:  # dk.upper() == "K"
                r.keep(+n, hl)
        return r

    def drop(self, op_and_value):
        op, value = op_and_value
        if value is None:
            value = 1
        dk, hl = tuple(op.upper())
        return +value, dk, hl

    def keep(self, op_and_value):
        op, value = op_and_value
        if value is None:
            value = 1
        dk, hl = tuple(op.upper())
        return +value, dk, hl

    def integer(self, sign_and_number):
        sign, number = sign_and_number
        if sign == "-":
            return -int(number)
        else:
            return +int(number)

    def paren(self, sign_and_expression):
        sign, expression = sign_and_expression
        if sign == "-":
            return -expression
        else:
            return +expression


parser = Lark(grammar, start='input')

while True:
    s = input("]] ")
    tree = parser.parse(s)
    tran = TreeToRolls().transform(tree)
    print(" total:", tran, end="\n\n")
