#!/usr/bin/env python3
# console.py


from larkparser import construct_parser
from randomroll import RandomRoll
from transformer import TreeToDice

try:
    import readline
except ModuleNotFoundError:
    READLINE = False
else:
    READLINE = True


PROMPT = "\n[d]> "


def run_console():
    print_welcome()
    dice_parser = construct_parser()
    transformer = TreeToDice(RandomRoll)
    while True:
        line = input(PROMPT)
        tree = dice_parser.parse(line)
        total = transformer.transform(tree)
        print("  total:", total)


def print_welcome():
    print("Greg's Console Dice Roller with Lark Parsing")
    if READLINE:
        print("  using readline module:\n    ", repr(readline), sep="")
    else:
        print("  readline module unavailable")


if __name__ == "__main__":
    run_console()
