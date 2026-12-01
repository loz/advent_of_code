import sys
from colorama import Fore
from operator import itemgetter

class Puzzle:

  def __init__(self):
    self.items = {}

  def process(self, text):
    for line in text.split('\n'):
      self.process_line(line)

  def process_line(self, line):
    if line != '':
      num = int(line)
      count = self.items.get(num, 0)
      count += 1
      self.items[num] = count

  def count(self, item):
    return self.items[item]

  def result1(self):
    items = []
    for k in self.items:
      count = self.items[k]
      items.append((k,count))
    pass
    sitems = sorted(items, key=itemgetter(1), reverse=True)
    one = sitems[0]
    two = sitems[1]
    three = sitems[2]
    print(one, two, three)
    print(one[0] * two[0] * three[0])

  def result(self):
    items = []
    for k in self.items:
      count = self.items[k]
      items.append((k,count))
    pass
    sitems = sorted(items, key=itemgetter(1))
    one = sitems[0]
    two = sitems[1]
    three = sitems[2]
    print(one, two, three)
    print(one[0] * two[0] * three[0])

if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
