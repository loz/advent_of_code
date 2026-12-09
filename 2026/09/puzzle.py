import sys
from colorama import Fore, Cursor, ansi

fb = 0
rq = 1
un = 3

STATEMAP = {
  fb: 'fb',
  rq: 'rq',
  un: 'un'
}

def statestr(state):
  value = []
  for s in list(state):
    value.append(STATEMAP[s])
  return ','.join(value)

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


  MAPPING = {
    #up, down, left, right => 
    (fb, fb, fb, fb) : '#',
    (fb, fb, rq, rq) : '-',
    (rq, rq, fb, fb) : '|',

    (fb, rq, fb, rq) : 'F',
    (fb, rq, rq, fb) : '7',
    (rq, fb, fb, rq) : 'L',
    (rq, fb, rq, fb) : 'J'
  }

  DELTAS = {
    0: ( 0,-1), #up
    1: ( 0, 1), #down
    2: (-1, 0), #left
    3: ( 1, 0)  #right
  }

  PAIRS = {
    0: 1, #up -> down
    1: 0, #down -> up
    2: 3, #left -> right
    3: 2  #right -> left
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

  def to_graph(self):
    def to_node(t):
      for k in self.MAPPING:
        if self.MAPPING[k] == t:
          return k
      return (un, un, un, un)

    nodes = {}
    for y in range(self.h):
      for x in range(self.w):
        t = self.trace_at(x,y)
        n = to_node(t)
        nodes[(x,y)] = n

    return nodes

  def resolve_edges(self, graph):
    resolved = 0
    for node in graph:
      x, y = node
      state = graph[node]
      newstate = []
      for d in range(4):
        od = self.PAIRS[d]
        delta = self.DELTAS[d]
        ox, oy = x + delta[0], y + delta[1]
        onode = (ox, oy)
        if onode not in graph:
          if state[d] not in [un, fb]:
            raise 'Error'
          else:
            newstate.append(fb)
        else:
          ostate = graph[onode]
          if state[d] != ostate[od]:
            if state[d] == un:
              newstate.append(ostate[od])
              resolved += 1
            elif ostate[od] != un:
              print('Failing To Resolve:', statestr(state), 'vs', statestr(ostate))
              raise 'Error'
            else:
              newstate.append(state[d])
          else:
            newstate.append(state[d])
      graph[node] = tuple(newstate)
    return resolved


  def display(self, graph, path, reset=True):
    time = 0
    if reset:
      print(Cursor.POS(0,0))
    for y in range(self.h):
      line = ""
      for x in range(self.w):
        n = graph[(x,y)]
        ch = '.'
        if n in self.MAPPING:
          ch = self.MAPPING[n]
        
        base = self.COSTS[ch]
        cost = base * (1 + y + (x*1000))
        time += cost

        if (x,y) in path:
          ch = Fore.GREEN + ch + Fore.RESET
        line += ch
      print(line)
    return time

     
  def calculate_target_length(self):
    count = 0
    for n in self.traces:
      if self.traces[n] != '#':
        count += 1
    return count

  def resolve_path(self, graph, target_len):
    
    def find_unresolved(graph):
      for n in graph:
        state = list(graph[n])
        if any(map(lambda x: x==un, state)):
          return n
      return None

    def suitable(loc, graph, state):
      state
      options = []
      for valid in self.MAPPING:
        if valid == (fb, fb, fb, fb):
          continue
        if all(
          state[d] == valid[d] or state[d] == un for d in range(4)
        ):
          options.append(valid)
      return options

    def make_consistent(loc, graph, trail, unresolved):
      x, y = loc
      state = graph[loc]
      for d in range(4):
        delta = self.DELTAS[d]
        pair  = self.PAIRS[d]
        ox, oy = x + delta[0], y + delta[1]
        oloc = (ox, oy)
        if oloc not in graph:
          if state[d] != fb:
            print('Bad')
            return False
        else:
          ostate = list(graph[oloc])
          #if loc == (1,1):
          #  print('Propagate 1,1', statestr(state), 'vs', oloc, ':', statestr(ostate), '@', d, 'vs', pair)
          if ostate[pair] != state[d]:
            if state[d] in [fb, rq] and ostate[pair] == un:
              ostatenew = list(ostate)
              ostatenew[pair] = state[d]

              trail.append((oloc, tuple(ostate)))
              update(graph, oloc, tuple(ostatenew), unresolved)
            else:
              print('Off', statestr(state), 'vs', statestr(ostate), d, 'vs', pair)
              print('? Propagate', loc, statestr(state), 'vs', oloc, ':', statestr(ostate), '@', d, 'vs', pair)
              print('Trail:', trail)
              #raise 'Huh?'
              return False
          else:
            pass
      return True

    def is_resolved(state):
      return not any(map(lambda x: x == un, list(state)))

    def update(graph, loc, newstate, unresolved):
      curstate = graph[loc]
      if is_resolved(curstate) and not is_resolved(newstate):
        unresolved.append(loc)
      else:
        if is_resolved(newstate) and not is_resolved(curstate):
          unresolved.remove(loc)
      graph[loc] = newstate
        

    def apply(graph, trail, path, decisions, unresolved):
      if len(decisions) == 0:
        return False
      decision = decisions[-1]
      #print('Applying:', decision)
      loc = decision['loc']
      options = decision['options']
      nxt = decision['next']
      if nxt >= len(options):
        return False #options exhausted
      marker = decision['marker']
      trail.append((loc, graph[loc]))
      option = options[nxt]
      
      #print(loc, '->', option, statestr(option), self.MAPPING[option])
      update(graph, loc, options[nxt], unresolved)

      decisions[-1]['next'] = nxt + 1
      if make_consistent(loc, graph, trail, unresolved):
        return True
      else:
        return False

    def rollback(graph, trail, path, decisions, unresolved):
      if len(decisions) == 0:
        return False
      decision = decisions[-1]
      #print('Rolling Back:', decision)
      loc = decision['loc']
      options = decision['options']
      nxt = decision['next']
      marker = decision['marker']
      while len(trail) > marker:
        oloc, ogstate = trail.pop()
        update(graph, oloc, ogstate, unresolved)
      if nxt < len(options):
        return True
      else:
        gone = decisions.pop()
        #Rollback trail to next marker
        if decisions:
          nmarker = decisions[-1]['marker']
          while len(trail) > nmarker:
            oloc, ogstate = trail.pop()
            update(graph, oloc, ogstate, unresolved)
        return True
      

    def resolve_loc(graph, loc, trail, path, decisions):
      #self.display(graph, path)
      state = graph[loc]
      options = suitable(loc, graph, state)
      #print('Resolving', loc, statestr(state), options)
      decision = {
        'loc': loc,
        'options': options,
        'next': 0,
        'marker': len(trail)
      }
      #print('Decision Frame:', decision)
      decisions.append(decision)


    trail = []
    path = []
    decisions = []
    unresolved = []
    for node in graph:
      if any(map(lambda x: x==un, list(graph[node]))):
        unresolved.append(node)

    toresolve = unresolved[0]
    resolve_loc(graph, toresolve, trail, path, decisions)
    while unresolved:
      #mpath = list(map(lambda x: x[0], trail))
      #self.display(graph, mpath) #, reset=False)
      #print('')
      if apply(graph, trail, path, decisions, unresolved):
        toresolve = find_unresolved(graph)
        if toresolve:
          resolve_loc(graph, toresolve, trail, path, decisions)
      else:
        if not rollback(graph, trail, path, decisions, unresolved):
          print('No more rollback possible')
          raise 'Stop'
    print('Resolved:')
    cost = self.display(graph, []) #, reset=False)
    print('Cost', cost)



  def result1(self):
    self.resolve()
    time = self.printboard()
    print('Time Cost', time)

  def result(self):
    self.resolve()
    graph = self.to_graph()
    count = -1
    while count != 0:
      count = self.resolve_edges(graph)
      #print('*'*20)
      #print(count, 'Edges resolved')
    #self.display(graph, [], reset=False)
    print('*'*20)
    loc = (1,2)
    state = graph[loc]
    print(loc, state, statestr(state))
    #return
    target_length = self.calculate_target_length()
    print(ansi.clear_screen(2))
    self.resolve_path(graph, target_length)
    #print(count, 'resolved')

if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
