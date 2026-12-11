import sys
from colorama import Fore, Cursor, ansi

fb = 0
rq = 1
un = 3

CONTINUE = 0
SUCCESS = 1
DEADEND = 3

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

  BETTERMAPPING = {
    #up, down, left, right => 
    (fb, fb, fb, fb) : '╳',
    (fb, fb, rq, rq) : '─',
    (rq, rq, fb, fb) : '│',

    (fb, rq, fb, rq) : '┌',
    (fb, rq, rq, fb) : '┐',
    (rq, fb, fb, rq) : '└',
    (rq, fb, rq, fb) : '┘'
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
      graph[node] = self.finalise_state(newstate)
    return resolved


  def display(self, graph, path, reset=False):
    time = 0
    if reset:
      print(Cursor.POS(0,0))
    for y in range(self.h):
      line = ""
      for x in range(self.w):
        n = graph[(x,y)]
        ch = '.'
        bch = '.'
        if n in self.MAPPING:
          ch = self.MAPPING[n]
          bch = self.BETTERMAPPING[n]
        
        base = self.COSTS[ch]
        cost = base * (1 + y + (x*1000))
        time += cost

        if (x,y) in path:
          bch = Fore.GREEN + bch + Fore.RESET
        line += bch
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
      #print('Make:', loc)
      queue = [(loc, 0)]
      visited = {}
      count = 0
      while queue:
        qloc, depth = queue.pop()
        x, y = qloc
        state = graph[qloc]
        count += 0
        visited[qloc] = True

        for d in range(4):

          delta = self.DELTAS[d]
          pair  = self.PAIRS[d]
          ox, oy = x + delta[0], y + delta[1]
          oloc = (ox, oy)

          if oloc not in graph:
            if state[d] != fb:
              return False
          #elif oloc not in visited:
          else:
            ostate = list(graph[oloc])
            if ostate[pair] != state[d]:
              if state[d] in [fb, rq] and ostate[pair] == un:
                #print(' '*depth, 'Prop to:', oloc, statestr(ostate))
                options = suitable(oloc, graph, ostate)
                if options:
                  if len(options) == 1:
                    ostatenew = options[0]
                    trail.append((oloc, tuple(ostate)))

                    update(graph, oloc, tuple(ostatenew), unresolved)

                    queue.append((oloc, depth+1))
                  else:
                    #print(' '*depth, 'Partial prop', oloc)
                    ostatenew = list(ostate)
                    ostatenew[pair] = state[d]
                    trail.append((oloc, tuple(ostate)))
                    update(graph, oloc, tuple(ostatenew), unresolved)
                else:
                  #Inconsistency
                  #print(' '*depth, 'I1: <', state[d], 'vs', ostate[pair], '>', statestr(state), ':', statestr(ostate), '@', d, pair)
                  return False
              else:
                #Inconsistency, abort prop
                #print(' '*depth, 'I2: <', state[d], 'vs', ostate[pair], '>', statestr(state), ':', statestr(ostate), '@', d, pair)
                return False
            else:
              #print(' '*depth, 'No Change:', oloc)
              pass
      #print('Worked', count, 'items')
      #Successfully worked que
      return True

    def is_resolved(state):
      rcount = 0
      fcount = 0
      for d in list(state):
        if d == rq:
          rcount += 1
        if d == fb:
          fcount += 1
      return rcount == 2 and fcount == 2

    def update(graph, loc, newstate, unresolved):
      curstate = graph[loc]
      if is_resolved(curstate) and not is_resolved(newstate):
        unresolved[loc] = None
      else:
        if is_resolved(newstate) and not is_resolved(curstate):
          unresolved.pop(loc, None)
      graph[loc] = newstate
        

    def nbrs(loc, state):
      x,y = loc
      cells = []
      for d in range(4):
        if state[d] == rq:
          delta = self.DELTAS[d]
          nx, ny = x + delta[0], y + delta[1]
          cells.append((nx,ny))
      return cells

    def check_closes_loop(graph, loc, state):
      visited = {}
      tovisit = [loc]
      while tovisit:
        node = tovisit.pop()
        visited[node] = True
        nodestate = graph[node]
        ncells = nbrs(node, nodestate)
        for n in ncells:
          if n in graph:
            if n not in visited:
              nstate = graph[n]
              if is_resolved(nstate):
                tovisit.append(n)
              else:
                #unresolved neighbor == unclosed
                return False, 0
          else:
            return False, 0
      return True, len(visited)

    def apply(graph, trail, path, decisions, unresolved, target_size):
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
        did, size = check_closes_loop(graph, loc, options[nxt])
        if did:
          #print('Closed Loop', size, 'vs', target_size)
          #if(size == target_size):
          #  print(len(unresolved))
          #  self.display(graph, [], reset=False)
          #  raise 'Stop'
          return size == target_size
        else:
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
    unresolved = {}
    count = 0
    for node in graph:
      if any(map(lambda x: x==un, list(graph[node]))):
        unresolved[node] = None

    toresolve = next(iter(unresolved), None)
    resolve_loc(graph, toresolve, trail, path, decisions)
    while unresolved:
      count += 1
      #mpath = list(map(lambda x: x[0], trail))
      #self.display(graph, mpath) #, reset=False)
      #print('')
      if apply(graph, trail, path, decisions, unresolved, target_len):
        if unresolved:
          toresolve = next(iter(unresolved), None)
          resolve_loc(graph, toresolve, trail, path, decisions)
      else:
        if count % 100000== 0:
          print('>', len(unresolved), 'unresovled after rollbacks', len(decisions), 'decisions', len(trail), 'trail')
          count = 0
        if not rollback(graph, trail, path, decisions, unresolved):
          print('No more rollback possible')
          raise 'Stop'
    print('Resolved:')
    cost = self.display(graph, []) #, reset=False)
    print('Cost', cost)


  def identify_strings(self, graph):
    def fetch_connection(graph, node):
      x, y = node
      state = graph[node]
      #print(statestr(state))
      if state not in self.MAPPING:
        raise 'Unresolved request'
      found = []
      for d in range(4):
        if state[d] == rq:
          deltas = self.DELTAS[d]
          ox, oy = x + deltas[0], y + deltas[1]
          found.append(((ox, oy), d))
      return tuple(found)

    def walk(graph, nfrom, nto, conn, visited):
      path = []
      walkend = nfrom
      #print('Walk:', nfrom, '->', nto)
      tovisit = [nto]
      walking = True
      node = nto
      while walking:
        nstate = graph[node]
        if nstate not in self.MAPPING or nstate == (fb, fb, fb, fb):
          walking = False #an end
        else:
          visited[node] = True
          path.append(node)
          walkend = node
          a, b = fetch_connection(graph, node)
          if a[0] not in visited:
            node = a[0]
            conn = a[1]
          elif b[0] not in visited:
            node = b[0]
            conn = b[1]
          else:
            #conn is from last node
            other = self.PAIRS[conn]
            if a[1] == other:
              node = a[0]
            else:
              node = b[0]
            walking = False #an end
      return ((walkend, conn, node), path)

    strings = []
    #print('Identifying strings')
    visited = {}
    for node in graph:
      if node in visited:
        continue

      nstate = graph[node]
      if nstate in self.MAPPING and nstate != (fb, fb, fb, fb):
        visited[node] = True
        #print('String From:', node)
        #left and right are effectively a, b in only two possible connections
        first, second = fetch_connection(graph, node)
        #print(node, 'first:', first, 'second:', second)
        rend, rpath = walk(graph, node, first[0], first[1], visited)
        lend, lpath  = walk(graph, node, second[0], second[1], visited)
        string = ((rend, lend), lpath + [node] + rpath)
        #print(string)
        strings.append(string)
      else:
        #print('Skip', node)
        pass

    return strings

  def join_strings(self, strings, graph):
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

    def string_str(string):
      ends = string[0]
      e1, e2 = ends
      return str(e1[0]) + ':' + str(e2[0])

    def find_out(option, n_in):
      for d in range(4):
        if option[d] == rq and d != n_in:
          return d
      raise 'Error'

    def propagate_update(graph, trail, loc, changed):
      x, y = loc
      cell = graph[loc]
      for d in changed:
        delta = self.DELTAS[d]
        oloc = x + delta[0], y+delta[1]
        if oloc in graph:
          od = self.PAIRS[d]
          other = graph[oloc]
          #TODO: Trigger rejection if inconsistent here
          if other[od] != cell[d] and other[od] == un:
            newother = list(other)
            newother[od] = cell[d]
            update(graph, trail, oloc, tuple(newother))
            #print('Change', loc, ':', oloc, '->', other, cell, ':', od, '->', d, '(', other[od], cell[d], ')')
            #self.display(graph, [], reset=False)
            #raise 'Stop'

    def update(graph, trail, loc, newstate):
      oldstate = graph[loc]
      changed = []
      for d in range(4):
        if oldstate[d] != newstate[d]:
          changed.append(d)
      trail.append((loc, oldstate))
      graph[loc] = newstate
      #print('Update', loc, ':', oldstate, '->', newstate, '->', self.MAPPING[newstate], changed)
      propagate_update(graph, trail, loc, changed)

    def rollback(graph, trail, marker):
      while len(trail) > marker:
        loc, ogstate  = trail.pop()
        #print('R:', loc, '->', ogstate)
        graph[loc] = ogstate

    def conflicts(loc, state, graph, invalids):
      if loc in invalids:
        return "collision with unbound"

      x, y = loc
      for d in range(4):
        delta = self.DELTAS[d]
        od = self.PAIRS[d]
        oloc = (x + delta[0], y+delta[1])
        if oloc not in graph:
          if state[d] != fb:
            return "inconsistent"
        else:
          other = graph[oloc]
          if other[od] != state[d] and other[od] != un:
            return "inconsistent"
      return False

    def rollback_choice(graph, trail, decisions):
      decision = decisions[-1]
      marker = decision['marker']
      options = decision['options']
      decision['index'] += 1
      index = decision['index']
 
      rollback(graph, trail, marker)

      if index == len(options):
        decisions.pop()
        return True
      else:
        return False

    def apply_trace(graph, trail, decisions):
      decision = decisions[-1]
      index = decision['index']
      loc = decision['loc']
      via = decision['via']
      option = decision['options'][index]
      target = decision['target']
      invalids = decision['invalids']
      trace_path = decision['trace_path']
      search_start = decision['search_start']
      strings_parent = decision['strings_parent']
      strings_child = decision['strings_child']
      strings_rest = decision['strings_rest']

      curstate = graph[loc]
      out = find_out(option, via)
      #print('Apply Trace', loc, statestr(cur), '->', statestr(option), ':', via)
      
      if loc not in graph:
        raise 'Invalid Ask'

      if loc == target:

        options = suitable(loc, graph, curstate)
        if len(options) != 1:
          raise 'Invalid State'
        update(graph, trail, loc, options[0])
        payload = {
          'parent': strings_parent,
          'child': strings_child,
          'rest': strings_rest,
          'start_cell': search_start,
          'end_cell': target,
          'trace_path': trace_path + [loc],
        }
        return (SUCCESS, payload)
      
      update(graph, trail, loc, option)
      x, y = loc
      delta = self.DELTAS[out]
      nx, ny = x + delta[0], y+delta[1]
      newloc = (nx, ny)
      newstate = graph[newloc]

      if newloc == target:
        #print('That One?')
        options = suitable(newloc, graph, newstate)
        if len(options) != 1:
          raise 'Invalid State'
        #print(options)
        update(graph, trail, newloc, options[0])
        #self.display(graph, [target], reset=False)
        #raise 'Trace Success'
        payload = {
          'parent': strings_parent,
          'child': strings_child,
          'rest': strings_rest,
          'start_cell': search_start,
          'end_cell': target,
          'trace_path': trace_path + [loc, newloc],
        }
        return (SUCCESS, payload)

      if newloc in trace_path:
        return (DEADEND, False)

      if (c := conflicts(newloc, newstate, graph, invalids)):
        #print('Conflict:', c)
        return (DEADEND, False)

      options = suitable(newloc, graph, newstate)
      while len(options) == 1:
        newoption = options[0]
        update(graph, trail, newloc, newoption)
        x, y = newloc
        trace_path += [newloc]

        out = find_out(newoption, out)
        delta = self.DELTAS[out]
        nx, ny = x + delta[0], y + delta[1]
        newloc = (nx, ny)
        newstate = graph[newloc]

        if newloc in trace_path:
          return (DEADEND, False)

        if newloc == target:
          options = suitable(newloc, graph, newstate)
          update(graph, trail, newloc, options[0])
          payload = {
            'parent': strings_parent,
            'child': strings_child,
            'rest': strings_rest,
            'start_cell': search_start,
            'end_cell': target,
            'trace_path': trace_path + [newloc],
          }
          return (SUCCESS, payload)

        if (c := conflicts(newloc, newstate, graph, invalids)):
          #print('Conflict:', c)
          return (DEADEND, False)

        if newloc not in graph:
          #print('*'*20, 'Invalid Ask', '*'*20)
          #self.display(graph, [], reset=False)
          raise 'Invalid Ask'
        else:
          options = suitable(newloc, graph, newstate)
      if options == []:
        return (DEADEND, False)
      else:
        bdecision = {
          'type': 'trace',
          'index': 0,
          'loc': newloc,
          'via': self.PAIRS[out],
          'marker': len(trail),
          'options': options,
          'invalids': invalids,
          'target': target,
          'trace_path': trace_path + [loc],
          "search_start": search_start,
          'strings_parent': strings_parent,
          'strings_child': strings_child,
          'strings_rest': strings_rest
        }
        #print('New Decision:', bdecision)
        decisions.append(bdecision)
        return (CONTINUE, None)

    def apply_join(graph, trail, decisions):
      decision = decisions[-1]
      index = decision['index']
      align = decision['options'][index]
      start, end = align
      invalids = decision['invalid']
      loc = start[2]
      via = start[1]
      begin = start[2]
      target = end[2]
      lstate = graph[loc]
      doinit = decision['init']
      strings_parent = decision['strings_parent']
      strings_child = decision['strings_child']
      strings_rest = decision['strings_rest']


      if doinit == index:
        decisions[-1]['init'] += 1
        #Build options for traversal
        tdecisions = []

        options = suitable(loc, graph, lstate)
        if not options:
          return (DEADEND, None)
          #raise 'No suitable, dead end'
        tdecision = {
          'type': 'trace',
          'index': 0,
          'loc': loc,
          'via': self.PAIRS[via],
          'marker': len(trail),
          'options': options,
          'invalids': invalids,
          'target': target,
          'trace_path': [],
          'search_start': loc,
          'strings_parent': strings_parent,
          'strings_child': strings_child,
          'strings_rest': strings_rest,
        }
        decisions.append(tdecision)
        return (CONTINUE, None)
      else:
        raise 'What now?'
    
    def apply_string_decision(graph, trail, decisions):
      decision = decisions[-1]
      #print('Apply:', decision)
      index = decision['index']
      doinit = decision['init']
      options = decision['options']
      a = decision['a']
      b = options[index]
      if doinit == index:
        #We are initted up to this index
        decisions[-1]['init'] += 1
        jdecisions = []

        invalids = {}
        for i in range(len(options)):
          if i != index:
            string = options[i]
            ends = string[0]
            e1, e2 = ends
            #the unresolved linking cells
            invalids[e1[2]] = True
            invalids[e2[2]] = True

        aends = a[0]
        bends = b[0]
        choices = [
          (aends[0], bends[0]),
          (aends[0], bends[1]),
          (aends[1], bends[0]),
          (aends[1], bends[1])
        ]
        jdecision = {
          'type': 'join',
          'init': 0, 
          'index': 0,
          'options': choices,
          'marker': len(trail),
          'invalid': invalids,
          'strings_parent': a,
          'strings_child': b,
          'strings_rest': options
        }
        decisions.append(jdecision)
        return (CONTINUE, None)
      else:
        raise 'What here?'

    def apply_decision(graph, trail, decisions):
      decision = decisions[-1]
      dtype = decision['type']
      if dtype == 'string':
        return apply_string_decision(graph, trail, decisions)
      elif dtype == 'join':
        return apply_join(graph, trail, decisions)
      elif dtype == 'trace':
        return apply_trace(graph, trail, decisions)
      else:
        print(dtype)
        raise 'Not Implemented'

    def merge_strings(parent, child, path, using):
      e1, e2 = using
      (p1, p2), ppath = parent
      (c1, c2), cpath = child

      part1 = None
      part2 = None

      if p1[2] == e1:
        part1 = p2
      elif p2[2] == e1:
        part1 = p1
      else:
        raise 'Not Implemented'

      if c1[2] == e2:
        part2 = c2
      elif c2[2] == e2:
        part2 = c1
      else:
        raise 'Not Implemented'

      newpath = ppath + path + cpath
      return ((part1, part2), newpath)

    def remove_option(options, option):
      newoptions = []
      for o in options:
        if option != o:
          newoptions.append(o)

      return newoptions
 
    def manhatten(loca, locb):
      ax, ay = loca
      bx, by = locb
      
      return  abs(ax-bx) + abs(ay-by)

    def manhatten_s(loc, string):
      stringends = string[0]
      ends = (stringends[0][0], stringends[1][0])
      return min(manhatten(loc, ends[0]), manhatten(loc, ends[1]))

    def sort_strings(ends, strings):
      e1x, e1y = ends[0][0][0], ends[0][0][1]
      e2x, e2y = ends[1][0][0], ends[1][0][1]
      starts = (ends[0][0], ends[1][0])
      return sorted(
        strings,
        key = lambda s: min(manhatten_s(starts[0], s), manhatten_s(starts[1], s))
      )

    print('*'*20 + 'join_strings' + '*'*20)
    self.display(graph, [])
    strings.sort(key=lambda s: len(s[1]), reverse=True)
    a = strings[0]
    rest = strings[1:]
    rest = sort_strings(a[0], rest)
    print('*'*20)
    print('Building String from:', a)
    print('Remaining:', len(rest))

    trail = []
    decisions = []
    
    decision = {
      'type': 'string',
      'a': a,
      'options': rest,
      'index': 0,
      'marker':  0,
      'init': 0,
    }

    decisions.append(decision)
    finished = False
    while not finished:
      outcome, result = apply_decision(graph, trail, decisions)
      if outcome == SUCCESS:
        #print('Result:')

        parent = result['parent']
        child = result['child']
        options = result['rest']
        rest = remove_option(options, child)
        start_cell = result['start_cell']
        end_cell = result['end_cell']
        trace_path = result['trace_path']

        #print('Parent', parent)
        #print('Child', child)
        #print('Rest', rest)
        #print('start', start_cell)
        #print('end', end_cell)

        merged = merge_strings(parent, child, trace_path, (start_cell, end_cell))

        rest = sort_strings(merged[0], rest)

        print('Remaining:', len(rest))
        #self.display(graph, merged[1])
        
        #if remaining is empty, we have our (potential) loop
        if parent == child:
          print('Closing Result')
          cost = self.display(graph, merged[1])
          print('Cost:', cost)
          return 

        if len(rest) == 0:
          #solution must join the two ends
          close = merged[0]
          decision = {
            'type': 'join',
            'init': 0,
            'index': 0,
            'options': [(close)],
            'marker': len(trail),
            'invalid': [],
            'strings_parent': merged,
            'strings_child': merged,
            'strings_rest': []
          }
          decisions.append(decision)
        else:
          #TODO: Optimization: Check for any isolated strings, and reject this if so
          #Build new decision from remaining
          decision = {
            'type': 'string',
            'a': merged,
            'options': rest,
            'index': 0,
            'marker':  len(trail),
            'init': 0,
          }
          decisions.append(decision)
      elif outcome == CONTINUE:
        pass
      elif outcome == DEADEND:
        #print('-'*20, 'PAIRING ROLLBACK', '-' * 20)
        #self.display(graph, [], reset=False)
        #print('-'*55)
        while finished := rollback_choice(graph, trail, decisions):
          if len(decisions) == 0:
            raise 'Outa Options'
      else:
        raise 'Invalide outcome'

  def finalise_state(self, state):
    fb_count = 0
    rq_count = 0
    uns = []
    for d in range(4):
      if state[d] == fb:
        fb_count += 1
      elif state[d] == rq:
        rq_count += 1
      else:
        uns.append(d)
    
    if fb_count == 2 and rq_count != 2:
      for u in uns:
        state[u] = rq
    elif rq_count == 2 and fb_count != 2:
      for u in uns:
        state[u] = fb
    return tuple(state)

  def resolve_loop_closures(self, strings, graph):
    def resolve_state(state, connid, newconn):
      newstate = list(state)
      newstate[connid] = newconn
      return self.finalise_state(newstate)

    def reject_looping(a, b, graph):
      #print('Protect', a, b)
      ashape = graph[a]
      ax, ay = a
      for d in range(4):
        deltas = self.DELTAS[d]
        oloc = (ax + deltas[0], ay + deltas[1])
        if oloc == b:
          bd = self.PAIRS[d]
          bshape = graph[b]
          #print('Protecting:', statestr(ashape), ':', statestr(bshape), d, '->', bd, 'forbidden')
          ashape = resolve_state(ashape, d, fb)
          bshape = resolve_state(bshape, bd, fb)
          graph[a] = ashape
          graph[b] = bshape
          #print('=>', statestr(ashape), ':', statestr(bshape))
        
    resolved = 0
    for string in strings:
      edges = string[0]
      outa = edges[0][2]
      outb = edges[1][2]
      #print('Outs:', outa, outb)
      ax, ay = outa
      bx, by = outb

      if ax == bx:
        if abs(ay-by) == 1:
          reject_looping(outa, outb, graph)
          resolved += 1
      elif ay == by:
        if abs(ax-bx) == 1:
          reject_looping(outa, outb, graph)
          resolved += 1
    print('Loops Avoided:', resolved)
    return resolved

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
    target_length = self.calculate_target_length()

    strings = self.identify_strings(graph)

    print('*'*20)
    self.display(graph, [])
    
    count = -1
    cost = 0
    while count != 0:
      count = self.resolve_loop_closures(strings, graph)
      print('*'*20)
      cost = self.display(graph, [])
      if count > 0:
        ecount = -1
        while ecount != 0:
          ecount = self.resolve_edges(graph)
          count
        strings = self.identify_strings(graph)

    print('Cost:', cost)


if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
