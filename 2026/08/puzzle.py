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
      #a = len(self.seed) + (n*(n+1)//2)
      #print(f'Step {n+1}: length {len(letters)} a:{a}')
    #print()
    #print(''.join(letters))
    #print(' ' * (self.start-1) + '^'*self.length)
    passchunk = letters[self.start-1:self.start+self.length-1]
    return ''.join(passchunk)

  def result1(self):
    password = self.generate()
    print('Password: ', password)

  def backtrack(self, letter, indent=0):
    def find_k(letter, n):
      k = 0
      a = 0
      while True:
        k = k + 1
        a = n + (k*(k+1)//2)
        if a >= letter:
          k = k -1
          a = n + (k*(k+1)//2)
          return (k, a)

    n = len(self.seed)
    kp, la = find_k(letter, n)
    k = kp+1
    lo = letter-la
    r = (2*k)-1
    if (letter-1) < n :
      lp = letter
      #print(' '*indent, letter, 'is', lo, 'after', la, 'chars @k=', k, 'range', r, '->', lp)
      return self.seed[letter-1] #letter
    else:
      lp = r - lo + 1
      #print(' '*indent, letter, 'is', lo, 'after', la, 'chars @k=', k, 'range', r, '->', lp)
      return self.backtrack(lp, indent+1)

  def result(self):
    target_start = self.start + 100000000000000
    #target_start = self.start
    targetlen = target_start + self.length
  
    letters = []
    mapped = []
    for i in range(self.length):
      letters.append(target_start + i)
    print('Calculate Letters:', letters)
    #l = self.backtrack(letters[0])
    #print(letters[0], '->', l)
    #return
    for letter in letters:
      l = self.backtrack(letter)
      mapped.append(l)
    print(''.join(mapped))

if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
