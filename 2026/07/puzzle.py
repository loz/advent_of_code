import sys
from colorama import Fore
from PIL import Image, ImageDraw

class Puzzle:

  def __init__(self):
    self.map = {}
    self.resolved = {}
    self.inverted = {}
    self.resolving = {}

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

  def resultx(self):
    location = self.resolve('SHOVEL')
    minx = location[0]
    maxx = location[0]
    miny = location[1]
    maxy = location[1]
    for loc in self.resolved:
      x, y = self.resolved[loc]
      if x < minx:
        minx = x
      if x > maxx:
        maxx = x
      if y < miny:
        miny = y
      if y > maxy:
        maxy = y
    print('Bounds:', (minx, miny), (maxx, maxy))
    w = maxx-minx
    h = maxy-miny
    img = Image.new("RGB", (w,h))
    d = ImageDraw.Draw(img)
    for loc in self.resolved:
      x, y = self.resolved[loc]
      ox = x-minx
      oy = y-miny
      d.point((ox,oy), fill=(255,255,255))
      
    img.show()

  def invert(self):
    inverted = {}
    for loc in self.map:
      for rule in self.map[loc]:
        left, right = rule
        if left == 'between':
          a, b = right
          an = inverted.get(a, [])
          an.append(loc)
          inverted[a] = an
          bn = inverted.get(b, [])
          bn.append(loc)
          inverted[b] = bn
        elif left != None:
          #Resolve right now, as is constant
          self.resolved[loc] = left
        else:
          a = right
          an = inverted.get(a, [])
          an.append(loc)
          inverted[a] = an
    self.inverted = inverted

  def tryiresolve(self,loc):
    if loc in self.resolved:
      return self.resolved[loc]
    
    for source in self.inverted[loc]:
      if source in self.resolved:
        print('iresolve:', loc, '<=', source)
      elif source in self.map:
        rules = self.map[source]
        print('iresolve:', loc, '<+', source, rules)

    return None

  def tryresolve(self, loc):
    if loc in self.resolved:
      return self.resolved[loc]
    if loc not in self.map:
      return None
    rules = self.map[loc]
    result = None
    for rule in rules:
      left, right = rule
      if right == None:
        result = left
      elif left == 'between':
        lloc = self.tryresolve(right[0])
        rloc = self.tryresolve(right[1])
        if lloc != None and rloc != None:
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
          result = (x,y)
      else:
        other = self.tryresolve(right)
        if other == None:
          return None
        x = other[0] + left[0]
        y = other[1] + left[1]
        result = (x,y)
    if result:
      self.resolved[loc] = result
    return result

  def iresolve(self, loc, indent=0):
    if loc in self.resolved:
      print(' ' * indent, '==', loc, self.resolved[loc])
      return loc
    self.resolving[loc] = True
    if loc in self.map:
      #Forward Resolve
      rules = self.map[loc]
      print(' ' * indent, 'Fwd  Resolve', loc, rules)
      for rule in rules:
        print(' ' * indent, '->', loc, rule)
        left, right = rule
        if left == 'between':
          a, b = right
          if a not in self.resolving:
            ar = self.iresolve(a, indent+1)
          if b not in self.resolving:
            br = self.iresolve(b, indent+1)
        else:
          print(' ' * indent, '??')
    else:
      #Back Resolve
      dependencies = list(set(self.inverted[loc]))
      print(' ' * indent,'Back Resolve', loc, dependencies)
      for dep in dependencies:
        if dep not in self.resolving:
          dresult = self.iresolve(dep, indent+1)
          

  def xiresolve(self, loc):
    toresolve = [loc]
    while toresolve:
      loc = toresolve.pop()
      self.resolving[loc] = True
      if loc in self.resolved:
        pass
      else:
        #print('Resolving', loc)
        if loc in self.inverted:
          #print(loc, '<=', self.inverted[loc])
          for lc in self.inverted[loc]:
            if lc not in self.resolving:
              toresolve.append(lc)
        if loc in self.map:
          for rule in self.map[loc]:
            #print(loc, '=>', rule)
            left, right = rule
            if right == None:
              pass
            elif left == 'between':
              if right[0] not in self.resolving:
                toresolve.append(right[0])
              if right[1] not in self.resolving:
                toresolve.append(right[1])
            else:
              if right not in self.resolving:
                toresolve.append(right)
    count = -1
    print('='*20)
    while count != 0:
      count = 0
      for loc in list(self.resolving.keys()):
        result = self.tryresolve(loc)
        if result:
          print(loc, '=', result)
          count += 1
          del self.resolving[loc]
        elif loc in self.map:
          print(loc, '->', self.map[loc])
        else:
          result = self.tryiresolve(loc)
          if result:
            print(loc, '=', result)
            count += 1
            del self.resolving[loc]
          else:
            print(loc, '<-', self.inverted[loc])
      print('===', count, 'resolved ===')


  def tograph(self):
    graph = {}
    for node in self.map:
      visits = graph.get(node, set([]))
      rules = self.map[node]
      for rule in rules:
        left, right = rule
        if right == None:
          visits.add(('val', left, None))
        elif left == 'between':
          #print(node, '-> {', right[0], right[1], '}')
          visits.add(('node', right[0], rule))
          visits.add(('node', right[1], rule))
        else:
          visits.add(('node', right, rule))
          #print(node, '->', right)
      graph[node] = visits
    return graph

  def bigraph(self, ograph):
    graph = {}
    for node in ograph:
      visits = ograph[node]
      nset = graph.get(node, set([]))

      for vnode in visits:
        ntype = vnode[0]
        if ntype == 'val':
          nset.add(vnode)
        else:
          nset.add(vnode)
          nval = vnode[1]
          vset = graph.get(nval, set([]))
          vset.add(('node', node, 'inverse'))
          graph[nval] = vset
      graph[node] = nset
    return graph

  def simplify(self, graph, loc):
    count = 0
    tovisit = [loc]
    visited = {}
    while tovisit:
      loc = tovisit.pop()
      visited[loc] = True
      nodes = graph[loc]
      if len(nodes) == 1:
        node = list(nodes)[0]
        ntype, ndest, nrule = node
        if ntype == 'node' and ndest not in visited:
          tovisit.append(ndest)
        elif ntype == 'val':
          print('Simplify?', loc, ndest)
      else:
        for node in nodes:
          ntype, val, nrule = node
          if ntype == 'node' and val not in visited:
            tovisit.append(val)
    return count

  def traverse(self, graph, loc):
    tovisit = [loc]
    visited = {}
    while tovisit:
      loc = tovisit.pop()
      visited[loc] = True
      nodes = list( graph[loc] )
      nstr = ""
      for node in nodes:
        ntype, val = node
        if ntype == 'node':
          nstr += ' ' + val
          if val not in visited: #and node in graph:
            tovisit.append(val)
        else:
          nstr = "\"" + str(val) + "\""
      print(loc, '-> {',  nstr,'}')

  def dumpgraph(self, graph):
    for node in graph:
      print(node, graph[node])

  def xxxresult(self):
    graph = self.tograph()
    bgraph = self.bigraph(graph)
    self.dumpgraph(bgraph)
    count = self.simplify(bgraph, 'X')
    print('Simplified', count)
    #self.dumpgraph(bgraph)
    #self.traverse(bgraph, 'X')

    #self.invert()
    #self.resolve('SHOVEL')
    #x = self.iresolve('X')
    #print('X', x)

  def result(self):
    self.invert
    for key in self.map:
      self.tryresolve(key)
    for key in self.map:
      if key not in self.resolved:
        if key in self.inverted:
          print(key, 'unresolved', self.inverted[key])
        if key in self.map:
          print(key, 'unresolved', self.map[key])
    
if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
