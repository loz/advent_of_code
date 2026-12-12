import sys
from colorama import Fore
from itertools import combinations
from collections import defaultdict

lt = 0
rt = 1
up = 2
dn = 3

MIRRORS = {
  lt: rt,
  rt: lt,
  up: dn,
  dn: up
}

class Puzzle:

  class Room:
    def __init__(self):
      self.mundane = []
      self.recursive = []
      self.w = 0
      self.h = 0

    def process_chunk(self, chunk):
      chunkmap = []
      for row in chunk.split('\n'):
        chunkmap.append([ch for ch in row])
      self.w = len(row)
      self.h = len(chunkmap)
      return chunkmap
        

    def process_recursive(self, chunk):
      self.recursive = self.process_chunk(chunk)

    def process_mundane(self, chunk):
      self.mundane = self.process_chunk(chunk)

    def recursive_at(self, x, y):
      return self.recursive[y][x]
    
    def mundane_at(self, x, y):
      return self.mundane[y][x]

    def distance(self, start, end):
      def nbrs(x, y):
        deltas = [ (0, 1), (0, -1), (1, 0), (-1, 0) ]
        others = []
        for d in deltas:
          nx, ny = x + d[0], y + d[1]
          if nx >= 0 and nx < self.w and ny >= 0 and ny < self.h:
            ch = self.mundane[ny][nx]
            if ch == '.':
              others.append((nx, ny))
        return others

      costs = {}
      tovisit = [(start, 0)]
      while tovisit:
        loc, distance = tovisit.pop()

        #update to better cost if we just found one
        if costs.get(loc, float("inf")) > distance:
          costs[loc] = distance

        if loc != end:
          ncells = nbrs(loc[0], loc[1])
          for cell in ncells:
            ndistance = distance + 1
            if costs.get(cell, float("inf")) > ndistance:
              costs[cell] = ndistance
              tovisit.append((cell, ndistance))
            
      return costs.get(end, None)

  def __init__(self):
    self.rooms = {}

  def process(self, text):
    text = text.strip()
    rooms = text.split('\n\n\n')
    for room in rooms:
      self.process_room(room)

    self.first = list(self.rooms)[0]
    room = self.rooms[self.first]
    self.rw = room.w
    self.rh = room.h

  def process_room(self, text):
    chunks = text.split('\n\n')
    room = self.Room()
    _, name, _ = chunks[0].split('"')
    room.process_recursive(chunks[1])
    room.process_mundane(chunks[2])

    self.rooms[name] = room

  def get_room(self, idx):
    return self.rooms[idx]
  
  def map_recursion(self, x, y, depth):
    walk = []

    debug = (126, 74)

    g_x, g_y = x, y
    for level in range(depth, -1, -1):
      grid_x, tile_x = divmod(g_x, self.rw)
      grid_y, tile_y = divmod(g_y, self.rh)

      walk.append( {
        'depth': level,
        'global': (g_x, g_y),
        'grid': (grid_x, grid_y),
        'tile': (tile_x, tile_y)
      })
      g_x, g_y = grid_x, grid_y

    if (g_x, g_y) != (0,0):
      raise 'Out of Bounds'

    current = self.start
    curtile = self.rooms[current]
    for loc in reversed(walk[1:]):
      #print(loc)
      tx, ty = loc['tile']
      if debug and debug == (x, y):
        print("lookup", loc['depth'], "from", current, "at", (tx, ty))
      current = curtile.recursive_at(tx, ty)
      if debug and debug == (x, y):
        print("selected", current)
      curtile = self.rooms[current]
    
    final = walk[0]
    tx, ty = final['tile']
    mapped = curtile.mundane_at(tx, ty)
 
    if debug and debug == (x, y):
      print('*'*20)
      for w in reversed(walk):
        print(w)
      print('*'*20)
      print("concrete", final['depth'], "from", current, "at", (tx, ty))
      print("selected", mapped)
      print((x,y),'->', mapped, final)

    return (tx, ty, mapped)

  def draw_fragment(self, size, depth):
    for y in range(size):
      row = ""
      for x in range(size):
        (rx, ry, name) = self.map_recursion(x,y,depth)
        #TODO: actually get cell in name
        ch = name
        row += ch
      print(row)
  
  def build_graph_nodes(self):
    print('*'*20 + ' BUILDING GRAPH NODES ' + '*'*20)
    mx, my = (self.rw // 2, self.rh // 2)
    ports = {
      lt: (0, my),
      rt: (self.rw-1, my),
      up: (mx, 0),
      dn: (mx, self.rh-1)
    }
    pairs = list(combinations(ports, 2))
    graphs = {}

    for g in self.rooms:
      room = self.rooms[g]
      #print('*'*20, g, '*'*20)
      #for row in room.mundane:
      #  print(''.join(row))
      dead = True
      connections = {}
      for p_in, p_out in pairs:
        distance = room.distance(ports[p_in], ports[p_out])
        if distance == None:
          #print(p_in, ':', ports[p_in], '->', p_out, ':', ports[p_out], 'unreachable')
          connections[(p_in, p_out)] = None
          connections[(p_out, p_in)] = None
        else:
          dead = False
          #print(p_in, ':', ports[p_in], '->', p_out, ':', ports[p_out], '=>', distance)
          connections[(p_in, p_out)] = distance
          connections[(p_out, p_in)] = distance
      node = {
        'dead': dead,
        'conns': connections
      }
      graphs[g] = node
    self.graphs = graphs
 

  def boundary_graph(self, rid, room, graph, boundaries, subgraphs):
    def shortest_path(start, end, graph, subgraphs):
      costs = defaultdict(lambda :  float("inf"))
      costs[start] = 0
      tovisit = [(start, 0)]
      endloc, endout = end
      while tovisit:
        cur, dist = tovisit.pop()
        
        curloc, inthru = cur
        node = graph[curloc]
        subnode = subgraphs[node['room']]

        if curloc == endloc:
          _exit = (inthru, endout)
          exitcost = subnode['conns'].get(_exit)
          if exitcost is not None:
            destcost = dist + exitcost
            if costs[end] > destcost:
              costs[end] = destcost
        else:
          #print('Visiting Node:', node)
          #print('VIA:', subnode)
          for link in node['conns']:
            if link == inthru:
              continue #don't use the way we came in
            #print(inthru, ' => ', link)
            linkcost = subnode['conns'][(inthru, link)]
            if linkcost == None:
              #print('Deadend')
              pass
            else:
              #print('cost', linkcost)
              _, dest = node['conns'][link]
              destcost = dist + linkcost
              location = (dest, MIRRORS[link])
              #print('Dest', location)
              if costs[location] > destcost:
                costs[location] = destcost
                tovisit.append( (location, destcost) )
      if end in costs:
        print('PATH:', costs[end])
        return costs[end]
      else:
        return None


    print('*'*20, 'GRAPH -> BOUNDARY', rid, '*'*20)
    flat_boundaries = []
    for b in boundaries:
      for d in boundaries[b]:
        flat_boundaries.append((b, d))
    paths_to_trace = combinations(flat_boundaries, 2)

    connections = {}
    #for row in room.recursive:
    #  print(''.join(row))
    for path in paths_to_trace:
      a, b = path
      cost = shortest_path(a, b, graph, subgraphs)
      if cost is not None:
        #print(a, b, cost)
        connections[(a, b)] = cost
        connections[(b, a)] = cost
      #else:
      #  print(a, b, 'No path')
    isDead = len(connections) == 0
    return {
      'room': rid,
      'dead': isDead,
      'conns': connections
    }
    raise 'stop'
    return connections

  def build_recursive_graphs(self):
    def conns_to_outs(conns):
      outs = {}
      for con in conns:
        if conns[con]:
          a, b = con
          outs[a] = True
          outs[b] = True
      return outs

    def nbrs(loc, conns):
      x, y = loc
      outs = conns_to_outs(conns)
      ports = {
        lt: (-1,0),
        rt: ( 1,0),
        up: (0,-1),
        dn: (0, 1)
      }
      others = {}
      for p in outs:
        d = ports[p]
        nx, ny = x + d[0], y + d[1]
        if nx >= 0 and nx < self.rw and ny >= 0 and ny < self.rh:
          others[p] = 'internal', (nx, ny)
        else:
          others[p] = 'external', p
      return others

    print('*'*20 + ' BUILDING GRAPH NODES ' + '*'*20)
    graphs = {}
    for g in self.rooms:
      room = self.rooms[g]
      graph = {}
      boundaries = {}
      for y in range(room.h):
        for x in range(room.w):
          gloc = (x, y)
          subroom = room.recursive[y][x]
          subgraph = self.graphs[subroom]
          
          node = {
            'room': subroom,
          }
          if subgraph['dead']:
            #cull this node
            node['dead'] = True
          else:
            node['dead'] = False
            conns = nbrs((x, y), subgraph['conns'])
            #print('*'*20)
            #print('G:', g, (x, y))
            #print(subgraph)
            #print('*'*20)
            links = {
            }
            #print(conns)
            for conn in conns:
              ctype, cloc = conns[conn]

              if ctype == 'internal':
                ox, oy = cloc
                other = room.recursive[oy][ox]
                othergraph = self.graphs[other]

                if not othergraph['dead']:
                  otherouts = conns_to_outs(othergraph['conns'])
                  mirror = MIRRORS[conn]
                  #print('OTHER:', (ox, oy), '->', other, ':>', otherouts, mirror in otherouts)
                  if mirror in otherouts:
                    links[conn] = (other, cloc)
              elif ctype == 'external':
                boundary = boundaries.get(gloc, [])
                boundary.append(cloc) #there is a boundary in this 'direction'
                boundaries[gloc] = boundary
            node['conns'] = links
            #print('*'*20)
            #print(g, (x, y), subroom, conns)
          graph[(x,y)] = node
      graphs[g] = self.boundary_graph(g, room, graph, boundaries, self.graphs)
    self.recursive_graph = graphs

  def result(self):

    self.build_graph_nodes()

    self.build_recursive_graphs()
    for room in self.recursive_graph:
      print('*'*20, room, '*'*20)
      graph = self.recursive_graph[room]
      if graph['dead']:
        print('>- dead -<')
      else:
        for conn in graph['conns']:
          print(conn, 'costs', graph['conns'][conn])

    depth = 8
    print('Room Size:', self.rw, 'x', self.rh)
    size = pow(self.rh, depth+1)
    print('Recursive Size:', size)
    self.start = 'T'
    starts = []
    for g in self.graphs:
      node = self.graphs[g]
      if not node['dead']:
        valid = False
        for con in node['conns']:
          if con[0] == lt: #enters from the left
            valid = True
        if valid:
          starts.append(g)

    print('Num Starting Points', len(starts))


if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
