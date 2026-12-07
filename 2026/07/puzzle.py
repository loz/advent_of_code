import sys
from colorama import Fore
from PIL import Image, ImageDraw
from scipy import sparse
from scipy.sparse.linalg import lsqr
import numpy as np
from collections import defaultdict
import util

class Puzzle:

  def __init__(self):
    self.map = {}
    self.resolved = {}
    self.inverted = {}
    self.resolving = {}
    self.numvars = 0
    self.variables = {}
    self.vlookup = {}

  def process(self, text):
    for line in text.split('\n'):
      self.process_line(line)

  def process_line(self, line):
    if line != '':
      loc, rest = line.split(' is ')
      rules = self.map.get(loc, [])
      if rest.find('at') != -1:
        rest = rest[2:]
        x, y = rest.split(',')
        x = int(x)
        y = int(y)
        rules.append(((x,y), None))
        self.map[loc] = rules
      elif rest.find('from') != -1:
        offset, other = rest.split(' from ')
        ox, oy = offset.split(',')
        ox = int(ox)
        oy = int(oy)
        rules.append(((ox, oy), other))
        self.map[loc] = rules
      else:
        rest = rest.replace('between ', '')
        a, b = rest.split(' and ')
        rules.append(('between', (a, b)))
        self.map[loc] = rules
      
  def resolve(self, loc):
    if loc in self.resolved:
      return self.resolved[loc]
    left, right = self.map[loc][0]
    if right == None:
      self.resolved[loc] = left
    elif left == 'between':
      lloc = self.resolve(right[0])
      rloc = self.resolve(right[1])
      x = 0
      y = 0
      if lloc[0] > rloc[0]:
        x = rloc[0] + (lloc[0]-rloc[0])//2
      else:
        x = lloc[0] + (rloc[0]-lloc[0])//2
      if lloc[1] > rloc[1]:
        y = rloc[1] + (lloc[1]-rloc[1])//2
      else:
        y = lloc[1] + (rloc[1]-lloc[1])//2
      self.resolved[loc] = (x, y)
    else:
      other = self.resolve(right)
      x = other[0] + left[0]
      y = other[1] + left[1]
      self.resolved[loc] = (x, y)
    #print(loc, 'resolved to', self.resolved[loc])
    return self.resolved[loc]
  
  def result1(self):
    location = self.resolve('SHOVEL')
    print('Resolved to', location)

  def add_equation(self, terms, rhs):
    n = len(self.rhs)
    for idx, term in terms:
      self.rows.append(n)
      self.cols.append(idx)
      self.data.append(term)
    self.rhs.append(rhs)

  def variable_number(self, key):
    if key not in self.variables:
      n = self.numvars 
      self.variables[key] = n
      self.vlookup[n] = key + 'x'
      self.vlookup[n+1] = key + 'y'
      self.numvars += 2
    return self.variables[key]

  def add_rule(self, key, rule):
    if rule[1] == None:
      x,y = rule[0]
      self.eqs_x.append( ({key: 1}, x) )
      self.eqs_y.append( ({key: 1}, y) )
    elif rule[0] == 'between':
      a, b = rule[1]

      self.eqs_x.append( ({key: 2, a: -1, b: -1}, 0) )
      self.eqs_y.append( ({key: 2, a: -1, b: -1}, 0) )
    else:
      c = rule[1]
      x, y = rule[0]
      self.eqs_x.append( ({key: 1, c: -1}, x) )
      self.eqs_y.append( ({key: 1, c: -1}, y) )



  def show_equation(self, i, matrix, b, residual_vec):
    terms = []
    row = matrix.getrow(i)
    for j, coeff in zip(row.indices, row.data):
      vj = self.vlookup[j]
      terms.append(f"{coeff:+g}*{vj}")
    print(f"eq {i}: {' '.join(terms)} = {b[i]}   (residual {residual_vec[i]:+.4f})")

  def result(self):
    self.eqs_x = []
    self.eqs_y = []

    for key in self.map:
      rules = self.map[key]
      for rule in rules:
        self.add_rule(key, rule)

    for e in range(len(self.eqs_x)):
      print(e, self.eqs_x[e], self.eqs_y[e])

    sol_x = util.solve(self.eqs_x)
    sol_y = util.solve(self.eqs_y)
    
    for var in ['X', 'SHOVEL']:
      print(var, ':', sol_x[var], sol_y[var])

    
if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
