import sys
from colorama import Fore

class Puzzle:

  def __init__(self):
    self.seed = None
    self.start = None
    self.length = None

  def process(self, text):
    text = text.strip('\n')
    lines = text.split('\n')
    seed = lines[0]
    _, seed = seed.split(': ')
    self.seed = seed
    start = lines[1]
    _, start = start.split(': ')
    start = int(start)
    self.start = start
    length = lines[2]
    _, length = length.split(': ')
    self.length = int(length)

  def generate(self):
    #print('Generate:')
    letters = [ch for ch in self.seed]
    n = 0
    while len(letters) < self.start+self.length:
      #print(f'Step {n+1}:')
      #print(''.join(letters))
      #print(' '*n + '^'*(n+1) + ' '*(len(letters)-(2*n)-1) + 'v'*(n+1))
      chunk = letters[n:(2*n)+1]
      chunk = reversed(chunk)
      letters += chunk
      #print(''.join(letters))
      #print()
      n = n + 1
    #print()
    #print(''.join(letters))
    #print(' ' * (self.start-1) + '^'*self.length)
    passchunk = letters[self.start-1:self.start+self.length-1]
    return ''.join(passchunk)

  def result(self):
    password = self.generate()
    print('Password: ', password)


if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
