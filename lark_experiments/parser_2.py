

try:
    import readline
except ModuleNotFoundError:
    print("readline module unavailable", end="\n\n")
else:
    print("using readline module:", repr(readline), sep="\n ", end="\n\n")

from lark import Lark  # , Transformer

DICE_GRAMMAR_FILE = 'dice_grammar_2.lark'

with open(DICE_GRAMMAR_FILE, 'r') as dgf:
    dice_grammar = dgf.read()

dice_parser = Lark(dice_grammar, start='expression')

while True:
    string = input("]] ")
    if string.strip() == "q":
        print(" quitting...", end="\n\n")
        break
    try:
        tree = dice_parser.parse(string)
    except Exception as exc:
        print(exc)
        continue
    print(tree.pretty())
