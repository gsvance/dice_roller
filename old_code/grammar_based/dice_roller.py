#!/usr/bin/env python3
# My attempt at implementing a DnD dice roller with an interactive prompt
# Quite the exercise in parsing and grammar... see notes in dice_grammar.txt

# Last modified 19 Sep 2020 by Greg Vance

import random
import readline

def main():
	"""Main prompt routine for the dice roller program."""
	
	prompt = "]] "
	print("GREG'S DICE ROLLER\n")
	
	while True:
		
		input_string = input(prompt)
		if input_string.strip() == "exit":
			break
		
		try:
			output_string = parse(input_string)
		except (SyntaxError, ValueError) as e:
			print(e)
			output_string = None
		
		if output_string is not None:
			print(output_string)
		
		print()

class DiceList:
	
		def __init__(self, number_of_dice, number_of_sides):
			if number_of_dice < 0:
				raise ValueError("cannot roll a negative number of dice")
			if number_of_sides < 1:
				raise ValueError("a die must have at least one side")
			self.n_dice = number_of_dice
			self.n_sides = number_of_sides
			self.dice = [self.roll_one() for n in range(self.n_dice)]
			print(f" {self.n_dice}d{self.n_sides}:", str(self))
		
		def roll_one(self):
			return random.randint(1, self.n_sides)
		
		def __str__(self):
			return "[ " + " ".join(str(d) for d in self.dice) + " ]"
		
		def __int__(self):
			return sum(self.dice)
		
		def drop_low(self, n):
			if not (0 <= n <= self.n_dice):
				raise ValueError(f"drop lowest {n} of {self.n_dice} dice")
			low_sort = sorted(self.dice[:self.n_dice])
			for m in range(n):
				self.dice.append(-low_sort[m])
		
		def drop_high(self, n):
			if not (0 <= n <= self.n_dice):
				raise ValueError(f"drop highest {n} of {self.n_dice} dice")
			high_sort = sorted(self.dice[:self.n_dice], reverse = True)
			for m in range(n):
				self.dice.append(-high_sort[m])

def parse(string):
	out, i = parse_line_expression(string, 0)
	assert i == len(string), f"unknown parse problem, stopped at i = {i}"
	return " Total: " + str(out)

def parse_line_expression(string, i):
	none, i = parse_opt_space(string, i)
	if i == len(string):
		return None, i
	out, i = parse_dice_expression(string, i)
	none, i = parse_opt_space(string, i)
	return int(out), i

def parse_opt_space(string, i):
	while i < len(string) and string[i] in (" ", "\t", "\n"):
		i += 1
	return None, i

def parse_dice_expression(string, i):
	add, i = parse_add_part(string, i)
	none, j = parse_opt_space(string, i)
	try:
		op, j = parse_add_op(string, j)
	except SyntaxError:
		return int(add), i
	none, i = parse_opt_space(string, j)
	dice, i = parse_dice_expression(string, i)
	if op == "+":
		return int(add) + int(dice), i
	elif op == "-":
		return int(add) - int(dice), i
	else:
		assert False, f"unknown dice expression problem, stopped at i = {i}"

def parse_add_op(string, i):
	if i == len(string):
		raise SyntaxError
	if string[i] in {"+", "-"}:
		return string[i], i + 1
	else:
		raise SyntaxError(f"add-op syntax error at i = {i}")

def parse_add_part(string, i):
	mul, i = parse_mul_part(string, i)
	none, j = parse_opt_space(string, i)
	try:
		op, j = parse_mul_op(string, j)
	except SyntaxError:
		return int(mul), i
	none, i = parse_opt_space(string, j)
	add, i = parse_add_part(string, i)
	if op == "*":
		return int(mul) * int(add), i
	elif op == "/":
		return int(mul) // int(add), i
	elif op == "%":
		return int(mul) % int(add), i
	else:
		assert False, f"unknown add part problem, stopped at i = {i}"

def parse_mul_op(string, i):
	if i == len(string):
		raise SyntaxError
	if string[i] in {"*", "/", "%"}:
		return string[i], i + 1
	else:
		raise SyntaxError(f"mul-op syntax error at i = {i}")

def parse_mul_part(string, i):
	try:
		return parse_roll(string, i)
	except SyntaxError:
		try:
			return parse_paren_expression(string, i)
		except SyntaxError:
			return parse_integer(string, i)

def parse_integer(string, i):
	sign, i = parse_opt_sign(string, i)
	num, i = parse_number(string, i)
	return sign * num, i

def parse_opt_sign(string, i):
	if i == len(string):
		raise SyntaxError
	sign = +1
	if string[i] in {"+", "-"}:
		sign = int(string[i] + "1") 
	none, i = parse_opt_space(string, i)
	return sign, i

def parse_number(string, i):
	digit, i = parse_digit(string, i)
	digits = [digit]
	while True:
		try:
			digit, j = parse_digit(string, i)
		except (SyntaxError, IndexError):
			return int("".join(digits)), i
		i = j
		digits.append(digit)

def parse_digit(string, i):
	if string[i] in {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9"}:
		return string[i], i + 1
	else:
		raise SyntaxError(f"digit syntax error at i = {i}")

def parse_paren_expression(string, i):
	sign, i = parse_opt_sign(string, i)
	if string[i] != "(":
		raise SyntaxError(f"paren expression syntax error at i = {i}")
	i += 1
	none, i = parse_opt_space(string, i)
	dice, i = parse_dice_expression(string, i)
	none, i = parse_opt_space(string, i)
	if string[i] != ")":
		raise SyntaxError(f"paren expression syntax error at i = {i}")
	i += 1
	return sign * int(dice), i

def parse_roll(string, i):
	try:
		ndice, j = parse_integer_or_paren(string, i)
		none, j = parse_opt_space(string, j)
		i = j
	except SyntaxError:
		ndice = 1
	d, i = parse_roll_op(string, i)
	none, i = parse_opt_space(string, i)
	nsides, i = parse_integer_or_paren(string, i)
	roll = DiceList(ndice, nsides)
	while True:
		try:
			none, j = parse_opt_space(string, i)
			drop, j = parse_drop(string, j)
		except SyntaxError:
			return roll, i
		i = j
		if drop[0] == "L":
			roll.drop_low(drop[1])
		elif drop[0] == "H":
			roll.drop_high(drop[1])
		else:
			assert False, f"unknown roll problem, stopped at i = {i}"

def parse_roll_op(string, i):
	if i == len(string):
		raise SyntaxError
	if string[i] in {"d", "D"}:
		return string[i], i + 1
	else:
		raise SyntaxError(f"roll-op syntax error at i = {i}")

def parse_integer_or_paren(string, i):
	try:
		return parse_paren_expression(string, i)
	except SyntaxError:
		return parse_integer(string, i)

def parse_drop(string, i):
	op, i = parse_drop_op(string ,i)
	none, j = parse_opt_space(string, i)
	try:
		value, j = parse_integer_or_paren(string, j)
	except SyntaxError:
		return (op.upper(), 1), i
	return (op.upper(), value), j

def parse_drop_op(string, i):
	if i == len(string):
		raise SyntaxError
	if string[i] in {"L", "H", "l", "h"}:
		return string[i], i + 1
	else:
		raise SyntaxError(f"drop-op syntax error at i = {i}")

main()

