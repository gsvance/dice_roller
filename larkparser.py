# larkparser.py


import lark


# File containing the dice grammar in Lark's EBNF language
DICE_GRAMMAR_FILE = "dice_grammar.lark"


def construct_parser():
    """Read the dice grammar file and return a Lark parser object."""
    # It turns out Lark has a class method that does what this function does
    # Oh well, at least we can encapsulate the values of the arguments here
    return lark.Lark.open(
        DICE_GRAMMAR_FILE,
        rel_to=__file__,
        start="expression",
        parser="lalr")


# If this file is being run directly, interactively test out the parser
if __name__ == "__main__":

    try:
        import readline
    except ModuleNotFoundError:
        print("no readline available for parser test", end="\n\n")
    else:
        print("found readline to use for parser test:", repr(readline),
              sep="\n ", end="\n\n")

    while True:

        line = input("test] ")
        if line.strip() == "q":
            print("quit", end="\n\n")
            break

        # It's very inefficient, but construct a new parser on each loop
        # This allows the grammar file to be easily modified while testing
        # Python doesn't have to be restarted to update the pareser's grammar
        try:
            dice_parser = construct_parser()
        except lark.GrammarError as error:
            print(type(error), error, sep="\n", end="\n\n")
            continue

        try:
            tree = dice_parser.parse(line)
        except lark.UnexpectedInput as error:
            print(type(error), error, sep="\n")
        else:
            print(tree.pretty())
