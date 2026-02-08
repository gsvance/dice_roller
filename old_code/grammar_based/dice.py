#!/usr/bin/env python3
# 

# Last modified 28 May 2020 by Greg Vance

from random import randint

# The string to use as a prompt in the interactive dice roller terminal
PROMPT = "]] "

OPERATORS = "dlh*/+-"
PARENS = "()"
NUMERICAL = "0123456789%."
WHITESPACE = " \t\n"

OPERATORS_BY_PREC = ['d', 'lh', '*/', '+-']



def roll_dice(number_of_dice, number_of_sides):
	"""Return a randomized list of ints representing a single dice roll of the
	form NdX, where N is number_of_dice and X is number_of_sides. For example,
	roll_dice(4, 6) might return [2, 6, 1, 4] or [3, 3, 5, 3].
	"""
	
	return [randint(1, number_of_sides) for n in range(number_of_dice)]

def lowest(l, k):
	return sorted(l)[:k]

def highest(l, k):
	return sorted(l)[-k:]

def make_tokens(string):
	"""fix double operators somwhere in here
	"""
	
	tokens = list()
	paren_level = 0
	i = 0
	
	while i < len(string):
		
		if string[i] in OPERATORS:
			tokens.append(('OPERATOR', string[i]))
		
		elif string[i] in PARENS:
			
			paren_level += (1 if string[i] == '(' else -1)
			if paren_level < 0:
				raise SyntaxError("paren mismatch at position {}".format(i))
			
			tokens.append(('PAREN', string[i]))
		
		elif string[i] in NUMERICAL:
			
			j = i + 1
			while j < len(string) and string[j] in NUMERICAL:
				j +=1
			number = string[i:j]
			i = j - 1
			
			if number == '%':
				x = 100
			else:
				try:
					x = int(number)
				except ValueError:
					x = float(number)
			tokens.append(('NUMBER', x))
		
		elif string[i] in WHITESPACE:
			pass
		
		else:
			raise SyntaxError("illegal character at position {}".format(i))
		
		i += 1
	
	return tokens



class DiceExpression:
	"""
	"""
	
	def __init__(self, string_or_tokens, is_tokens=False):
		"""
		"""
		
		if is_tokens:
			self.tokens = string_or_tokens
		else:
			self.tokens = make_tokens(string_or_tokens)
		
		# Search for parens
		self.grouped = list()
		i = 0
		while i < len(self.tokens):
			if self.tokens[i][0] != 'PAREN':
				self.grouped.append(self.tokens[i])
			else:
				level = 1
				j = i
				while level > 0:
					j += 1
					if self.tokens[j][0] == 'PAREN':
						level += (1 if self.tokens[j][1] == '(' else -1)
				paren_expr = DiceExpression(self.tokens[i+1:j], True)
				self.grouped.append(('PAREN EXPR', paren_expr))
				i = j
			i+=1
		
		# Check for base cases
		if len(self.grouped) == 0:
			self.value = None
			self.left = None
			self.right = None
			self.op = None
		elif len(self.grouped) == 1:
			assert self.grouped[0][0] == 'NUMBER'
			self.value = self.grouped[0][1]
			self.left = None
			self.right = None
			self.op = None
		
		# search for operators, starting with the *lowest* priority
		priority = len(OPERATORS_BY_PREC) - 1
		while priority >= 0:
			i = 0
			while i < len(self.grouped):
				if self.grouped[i][0] == 'OPERATOR' and self.grouped[i][1] \
					in OPERATORS_BY_PREC[priority]:
					self.op = self.grouped[i][1]
					self.left = DiceExpression(self.grouped[:i])
					self.right = DiceExpression(self.grouped[i+1:])
					self.value = None
					return
		
		assert False
	
	def evaluate(self, do_sum=False):
		"""
		"""
		
		if len(self.grouped) == 0:
			return ("", None)
		elif len(self.grouped) == 1:
			return (str(self.value), self.value)
		elif self.op == '+':
			lv, lt = self.left.evaluate(True)
			rv, rt = self.right.evaluate(True)
			return (lv + '+' + rv, lt + rt)
		elif self.op == '-':
			lv, lt = self.left.evaluate(True)
			rv, rt = self.right.evaluate(True)
			return (lv + '-' + rv, lt - rt)
		elif self.op == '*':
			lv, lt = self.left.evaluate(True)
			rv, rt = self.right.evaluate(True)
			return (lv + '*' + rv, lt * rt)
		elif self.op == '/':
			lv, lt = self.left.evaluate(True)
			rv, rt = self.right.evaluate(True)
			return (lv + '/' + rv, lt / rt)
		elif self.op == 'l':
			lv, lt = self.left.evaluate()
			rv, rt = self.right.evaluate()
			l = [-x for x in lowest(lt, rt)]
			if do_sum:
				return (lv + str(l), sum(lt + l))
			else:
				return (lv + str(l), lt + l)
		elif self.op == 'h':
			lv, lt = self.left.evaluate()
			rv, rt = self.right.evaluate()
			h = [-x for x in highest(lt, rt)]
			if do_sum:
				return (lv + str(h), sum(lt + h))
			else:
				return (lv + str(h), lt + h)
		elif self.op == 'd':
			lv, lt = self.left.evaluate()
			rv, rt = self.right.evaluate()
			d = roll_dice(lt, rt)
			if do_sum:
				return (str(d), sum(d))
			else:
				return (str(d), d)



def main():
	"""
	"""
	
	print("DICE ROLLER\n")
	
	string = input(PROMPT).lower()
	
	while string.lower() != "exit":
		
		if string.strip() != "":
			
			expression = DiceExpression(string)
			verbose, total = expression.evalute()
			
			print(" " * len(PROMPT) + verbose)
			print(" " * len(PROMPT) + "Total: " + str(total))
		
		print()
		
		string = input(PROMPT).lower()

main()


