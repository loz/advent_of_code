import sys
from colorama import Fore

class Puzzle:

  def __init__(self):
    self.map = []

  def process(self, text):
    for line in text.split('\n'):
      self.process_line(line)

  def process_line(self, line):
    if line != '':
      row = []
      for ch in line:
        row.append(ch)
      self.map.append(row)

  def at(self, x, y):
    return self.map[y][x]

  def count_squares(self):
    count = 0
    for size in range(1,len(self.map)):
      #print('Counting size', size)
      for y in range(len(self.map)-size):
        for x in range(len(self.map[0])-size):
          if self.at(x, y) == '#' and \
             self.at(x+size, y) == '#' and \
             self.at(x, y+size) == '#' and \
             self.at(x+size, y+size) == '#':
             #print('Square at', (x, y))
             count += 1
    return count

  def count_rotations(self):
    count = 0
    for size in range(1,len(self.map)):
      #print('Counting size', size)
      for y in range(len(self.map)-size):
        for x in range(len(self.map[0])-size):
          for d in range(1,size):
            #print('At', (x,y), 'Size', size, 'Rot', d)
            ax = x+d
            by = y+d
            cx = x+size-d
            dy = y+size-d
            #print((ax,y), (x+size, by), (cx, y+size), (x,dy))
            if self.at(ax, y) == '#' and \
               self.at(x+size, by) == '#' and \
               self.at(x, dy) == '#' and \
               self.at(cx, y+size) == '#':
               count += 1


    return count

  def result1(self):
    count = self.count_squares()
    print('Total Squares:', count)

  def result(self):
    count = self.count_squares()
    count2 = self.count_rotations()
    print('Total Squares:', count+count2)

if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
