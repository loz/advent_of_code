import sys
from colorama import Fore

class Puzzle:

  COSTS = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
    '.': 0,
    '#': 0
  }

  def __init__(self):
    self.traces = {}
    self.w = 0
    self.h = 0

  def process(self, text):
    for line in text.split('\n'):
      self.process_line(line)

  def process_line(self, line):
    if line != '':
      x = 0
      for ch in line:
        self.traces[(x,self.h)] = ch
        x += 1
      self.w = x
      self.h += 1

  def candidates(self, x, y, given=None):
    options = set(['|', '-', 'F', '7', 'L', 'J'])
    up = self.trace_at(x, y-1, given)
    dn = self.trace_at(x, y+1, given)
    lt = self.trace_at(x-1, y, given)
    rt = self.trace_at(x+1, y, given)
    if up in ['#', 'L', 'J', '-']:
      options = options - set(['|', 'L', 'J'])
    elif up in ['|', 'F', '7']:
      options = options - set(['-', 'F', '7'])

    if dn  in ['#', 'F', '7', '-']:
      options = options - set(['|', 'F', '7'])
    elif dn in ['|', 'L', 'J']: 
      options = options - set(['-', 'L', 'J'])

    if lt in ['#', 'J', '7', '|']:
      options = options - set(['-', '7', 'J'])
    elif lt in ['-', 'F', 'L']: 
      options = options - set(['|', 'F', 'L'])

    if rt in ['#', 'L', 'F', '|']:
      options = options - set(['-', 'F', 'L'])
    elif rt in ['-', '7', 'J']:
      options = options - set(['|', 'J', '7'])

    return list(options)

  def trace_at(self, x, y, given = None):
    if given:
      return given.get((x,y), '#')
    else:
      return self.traces.get((x,y), '#')

  def resolve(self):
    count = -1
    while count != 0:
      count = 0
      for y in range(self.h):
        for x in range(self.w):
          trace = self.trace_at(x,y)
          if trace == '.':
            candidates = self.candidates(x,y)
            if len(candidates) == 1:
              r = candidates[0]
              #print((x,y), trace, candidates, '->', r)
              count += 1
              self.traces[(x,y)] = r
            else:
              #print((x,y), trace, candidates)
              pass
          else:
            #print((x,y), trace)
            pass
      print(count, 'Resolved')

  def printboard(self, given=None):
    time = 0
    for y in range(self.h):
      line = ""
      for x in range(self.w):
        t = self.trace_at(x,y, given)
        base = self.COSTS[t]
        cost = base * (1 + y + (x*1000))
        #print(cost, '(', base, '* (1 +', y, '+ (', x, '*1000))')
        time += cost
        line += t
      print(line)
    return time

  def _follow(self, x, y, t, frm, traces, visited):
    frx, fry = frm
    nvisited = {**visited, (x,y): t}
    if t == '-':
      if frx == x-1: #going right
        return self._trace(x+1, y, (x,y), traces, nvisited)
      else: #going left
        return self._trace(x-1, y, (x,y), traces, nvisited)
    elif t == '|':
      if fry == y-1: #going down
        return self._trace(x, y+1, (x,y), traces, nvisited)
      else: #going up
        return self._trace(x, y-1, (x,y), traces, nvisited)
    elif t == 'F':
      if fry == y+1: #going up->right
        return self._trace(x+1, y, (x,y), traces, nvisited)
      else: #going left->down
        return self._trace(x, y+1, (x,y), traces, nvisited)
    elif t == '7':
      if fry == y+1: #going up->left
        return self._trace(x-1, y, (x,y), traces, nvisited)
      else: #going right->down
        return self._trace(x, y+1, (x,y), traces, nvisited)
    elif t == 'L':
      if fry == y-1: #going dn->right
        return self._trace(x+1, y, (x,y), traces, nvisited)
      else: #going left->up
        return self._trace(x, y-1, (x,y), traces, nvisited)
    elif t == 'J':
      if fry == y-1: #going dn->left
        return self._trace(x-1, y, (x,y), traces, nvisited)
      else: #going right->up
        return self._trace(x, y-1, (x,y), traces, nvisited)

  def _trace(self, x, y, frm, traces, visited):
    if x == 0 and y == 0:
      return (traces, len(visited))
    elif (x,y) in visited:
      return (traces, len(visited))

    #print('Trace', (x,y), len(visited))

    t = self.trace_at(x,y, traces)
    if t == '.':
      best = None
      bestv = 0
      for c in self.candidates(x,y, traces):
        ntraces = {**traces, (x,y): c}
        (traced, v) = self._follow(x, y, c, frm, ntraces, visited)
        #print(c, 'traced', v)
        if v > bestv:
          best = traced
          bestv = v
      return (best, bestv)
    else:
      return self._follow(x,y,t,frm, traces, visited)

  def trace_path(self):
    x, y = 0, 0
    t = self.trace_at(x,y)
    visited = {(x,y):t}
    return self._trace(x+1,y, (x,y), self.traces, visited)

  def result1(self):
    self.resolve()
    time = self.printboard()
    print('Time Cost', time)

  def result(self):
    self.resolve()
    (path, v)  = self.trace_path()
    print('Visited', v, 'vs', self.w * self.h)
    time = self.printboard(path)
    print('Time Cost', time)


if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
