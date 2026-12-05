import sys
from colorama import Fore
import itertools as it

class Puzzle:

  def __init__(self):
    self.instructions = []

  def process(self, text):
    text = text.strip()
    for line in text.split(' '):
      self.process_token(line)

  def process_token(self, token):
    token = token[1:-1]
    operation = None
    if token[0] == '*':
      token = token[1:]
      operation = ('mul', int(token))
    elif token[0] == '/':
      token = token[1:]
      operation = ('div', int(token))
    elif token[0] == 'o':
      operation = ('oct', None)
    elif token[0] == 'b':
      operation = ('bksp', None)
    elif token.find('->') != -1:
      left, right = token.split('->')
      operation = ('rep', (int(left), int(right)))
    else:
      operation = ('push', int(token))
    self.instructions.append(operation)

  def compute(self, state, operation):
    newstate = state
    op, operand = operation
    if op == 'push':
      newstate = int(str(state) + str(operand))
    elif op == 'mul':
      newstate = state * operand
    elif op == 'div':
      newstate = state // operand
    elif op == 'rep':
      a, b = operand
      newstate = int( str(state).replace(str(a), str(b)) )
    elif op == 'oct':
      newstate = int(oct(state)[2:])
    elif op == 'bksp':
      if len(str(state)) == 1:
        return 0
      newstate = int( str(state)[:-1] )
    return newstate

  def pset(self, presses):
    press = []
    for p in presses:
      op, operand = p
      if op == 'push':
        press.append('[' + str(operand) + ']')
      elif op == 'mul':
        press.append('[*' + str(operand) + ']')
      elif op == 'div':
        press.append('[/' + str(operand) + ']')
      elif op == 'rep':
        a, b = operand
        press.append('[' + str(a) + '->' + str(b) + ']')
      elif op == 'oct':
        press.append('[oct]')
      elif op == 'bksp':
        press.append('[bksp]')
    return ' '.join(press)
    
  def calculate(self, buttons):
    state = 0
    for button in buttons:
      state = self.compute(state, button)
    return state

  def result1(self):
    seen = {}
    one = it.product(self.instructions, repeat=1)
    two = it.product(self.instructions, repeat=2)
    three = it.product(self.instructions, repeat=3)
    combos = [one, two, three]
    for buttons in combos:
      for bset in buttons:
        result = self.calculate(bset)
        print(self.pset(bset), '=>', result)
        seen[result] = True
    numbers = sorted(seen.keys())
    print(numbers)
    print('Total', sum(numbers))

  def result(self):
    tovisit = [0]
    visited = {}
    while tovisit:
      state = tovisit.pop()
      visited[state] = True
      for button in self.instructions:
        newstate = self.compute(state, button)
        if len(str(newstate)) <= 4 and newstate not in visited:
          tovisit.append(newstate)
    numbers = sorted(visited.keys())
    print('Total', sum(numbers))

if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
