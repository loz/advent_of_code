import sys
from colorama import Fore
from itertools import combinations
from collections import defaultdict
import heapq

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
    #print('*'*20 + ' BUILDING GRAPH NODES ' + '*'*20)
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
          #connections[(p_in, p_out)] = None
          #connections[(p_out, p_in)] = None
          pass
        else:
          dead = False
          #print(p_in, ':', ports[p_in], '->', p_out, ':', ports[p_out], '=>', distance)
          connections[((None, p_in), (None, p_out))] = distance
          connections[((None, p_out), (None, p_in))] = distance
      node = {
        'dead': dead,
        'conns': connections
      }
      graphs[g] = node
    self.graphs = graphs
 

  def boundary_graph(self, rid, room, graph, boundaries, subgraphs):
    def shortest_path(start, end, graph, subgraphs):
      # The search state includes the exact entry port: reaching one child
      # region through different boundary ports can allow different exits.
      costs = {start: 0}
      tovisit = [(0, start)]
      endloc, endport = end
      best_end = float("inf")

      while tovisit:
        dist, cur = heapq.heappop(tovisit)
        if dist != costs.get(cur):
          continue
        if dist >= best_end:
          break

        curloc, inthru = cur
        node = graph[curloc]
        subnode = subgraphs[node['room']]

        # A destination boundary is an exit port, not an arrival state. Check
        # its exact entry-to-exit cost, but keep searching if this arrival
        # cannot reach that port; another arrival at this cell may be viable.
        if curloc == endloc:
          exitcost = subnode['conns'].get((inthru, endport))
          if exitcost is not None:
            best_end = min(best_end, dist + exitcost)

        # Traverse adjacent children only when this exact entry can reach the
        # chosen exit port in the current child.
        for exitport, link in node['conns'].items():
          if exitport == inthru:
            continue  # Returning immediately through the same port is redundant.

          linkcost = subnode['conns'].get((inthru, exitport))
          if linkcost is None:
            continue

          # The link retains the neighbor's exact matching entry port. Count
          # one grid step for crossing the seam between these child regions.
          _, destloc, next_entryport = link
          next_state = (destloc, next_entryport)
          destcost = dist + linkcost + 1
          if destcost < costs.get(next_state, float("inf")):
            costs[next_state] = destcost
            heapq.heappush(tovisit, (destcost, next_state))

      return None if best_end == float("inf") else best_end


    #print('*'*20, 'GRAPH -> BOUNDARY', rid, '*'*20)

    # Keep each region boundary port distinct from the child-local port used
    # by the path search inside that child.
    flat_boundaries = []
    for loc, child_ports in boundaries.items():
      for child_port in child_ports:
        child_pos, side = child_port

        # Nest one coordinate frame per expansion level while keeping side
        # as the scalar direction used by neighboring-region matching.
        summary_pos = loc if child_pos is None else (loc, child_pos)
        summary_port = (summary_pos, side)

        search_state = (loc, child_port)

        flat_boundaries.append( (summary_port, search_state) )
    """
    flat_boundaries = []
    for b in boundaries:
      for d in boundaries[b]:
        flat_boundaries.append((b, d))
    """
    paths_to_trace = combinations(flat_boundaries, 2)

    connections = {}
    #for row in room.recursive:
    #  print(''.join(row))
    for path in paths_to_trace:
      (summary_a, search_a), (summary_b, search_b) = path
      cost = shortest_path(search_a, search_b, graph, subgraphs)
      if cost is not None:
        connections[(summary_a, summary_b)] = cost
        connections[(summary_b, summary_a)] = cost
      """
      a, b = path
      cost = shortest_path(a, b, graph, subgraphs)
      if cost is not None:
        #print(a, b, cost)
        connections[(a, b)] = cost
        connections[(b, a)] = cost
      #else:
      #  print(a, b, 'No path')
      """
    isDead = len(connections) == 0
    return {
      'room': rid,
      'dead': isDead,
      'conns': connections
    }

  def build_recursive_graphs(self, nextgraphs, depth):
    def conns_to_ports(conns):
      ports = set()
      
      for (port_a, port_b), cost in conns.items():
        if cost is None:
          continue
        ports.add(port_a)
        ports.add(port_b)

      return ports

    def edge_offset(port):
      loc, direction = port
      if loc == None:
        return None

      # Summary positions nest a coordinate pair for each expansion level.
      # Compare the along-edge coordinate at every level, not one component
      # of the nested tuple, so aligned ports remain matched at greater depth.
      axis = 1 if direction in (lt, rt) else 0
      levels = []

      def collect_coordinate_levels(position):
        if position is None:
          return
        if (isinstance(position, tuple) and len(position) == 2
            and all(isinstance(value, int) for value in position)):
          levels.append(position)
          return
        for part in position:
          collect_coordinate_levels(part)

      collect_coordinate_levels(loc)
      return tuple(position[axis] for position in levels)

    def edge_match(port1, port2):
      return edge_offset(port1) == edge_offset(port2)

    def nbrs(loc, conns):
      x, y = loc
      ports = conns_to_ports(conns)
      deltas = {
        lt: (-1,0),
        rt: ( 1,0),
        up: (0,-1),
        dn: (0, 1)
      }
      others = {}
      for port in ports:
        p_pos, p_dir = port
        d = deltas[p_dir]

        nx, ny = x + d[0], y + d[1]
        if nx >= 0 and nx < self.rw and ny >= 0 and ny < self.rh:
          others[port] = 'internal', (nx, ny)
        else:
          others[port] = 'external', port
      return others

    print('*'*20 + ' BUILDING RECUR NODES @' + str(depth) + ' ' + '*'*20)
    graphs = {}
    for g in self.rooms:
      room = self.rooms[g]
      graph = {}
      boundaries = {}
      for y in range(room.h):
        for x in range(room.w):
          gloc = (x, y)
          subroom = room.recursive[y][x]
          #subgraph = self.graphs[subroom]
          subgraph = nextgraphs[subroom]
          
          node = {
            'room': subroom,
          }
          if subgraph['dead']:
            #cull this node
            node['dead'] = True
          else:
            node['dead'] = False

            conns = nbrs((x, y), subgraph['conns'])
            links = {
            }
            for conn in conns:
              ctype, cloc = conns[conn]
              cnloc, cndir = conn

              if ctype == 'internal':
                ox, oy = cloc
                other = room.recursive[oy][ox]
                #othergraph = self.graphs[other]
                othergraph = nextgraphs[other]

                if not othergraph['dead']:
                  #otherouts = conns_to_outs(othergraph['conns'])
                  otherports = conns_to_ports(othergraph['conns'])

                  mirror = MIRRORS[cndir]
                  matches = [
                    op for op in otherports if op[1] == mirror and edge_match(op, conn)
                  ]

                  if matches:
                    if len(matches) > 1:
                      raise 'Inconsitency Detected'
                    else:
                      links[conn] = (other, cloc, matches[0])
              elif ctype == 'external':
                boundary = boundaries.get(gloc, [])
                boundary.append(cloc) #there is a boundary in this 'direction'
                boundaries[gloc] = boundary

            node['conns'] = links
            #print('*'*20)
            #print(g, (x, y), subroom, conns)
          graph[(x,y)] = node
      graphs[g] = self.boundary_graph(g, room, graph, boundaries, nextgraphs)
    return graphs

  def result(self):
    depth = 8
    self.build_graph_nodes()
    curgraphs = self.graphs
    curgraphs = self.build_recursive_graphs(curgraphs, depth)
    for d in range(depth, 0, -1):
      curgraphs = self.build_recursive_graphs(curgraphs, d)

    #for room in curgraphs:
    #  print(room, curgraphs[room])

    # The expanded workshop is rooted at one T room; paths through summaries
    # for other room types are not valid whole-map answers.
    root_graph = curgraphs['T']
    minfound = float("inf")
    if not root_graph['dead']:
      for conn, thiscost in root_graph['conns'].items():
        a, b = conn
        if a[1] == lt and b[1] == rt:
          print('Path Found at cost:', thiscost)
          minfound = min(minfound, thiscost)
    print('Best path:', minfound)


if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
