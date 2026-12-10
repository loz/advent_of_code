import sys
from colorama import Fore
from collections import defaultdict, deque

import heapq

OPS = {
  (1, 0): 'R',
  (0, 1): 'D',
  (-1,0): 'L',
  (0,-1): 'U'
}

DELTAS = {
  'R': ( 1, 0),
  'D': ( 0, 1),
  'L': (-1, 0),
  'U': ( 0,-1)
}

class Puzzle:
  class Region:
    def __init__(self):
      self.w = 0
      self.h = 0
      self.map = []

    def process(self, text):
      for line in text.split('\n'):
        line = line.strip()
        self.process_line(line)

    def process_line(self, line):
      self.w = len(line)
      self.map.append(line)
      self.h = len(self.map)

    def at(self, x, y):
      return self.map[y][x]

    def _find_x(self, xchar):
      xlist = []
      for y in range(self.h):
        for x in range(self.w):
          if self.map[y][x] == xchar:
            xlist.append((x,y))
      return xlist

    def find_robots(self):
      return self._find_x('@')

    def find_shelters(self):
      return self._find_x('S')

    def seek_shelter_delta(self, robot, inclusive = True):
      def nbrs(x, y):
        locs = []
        for d in [(-1,0), (1, 0), (0, -1), (0, 1)]:
          op = OPS[d]
          dx = x + d[0]
          dy = y + d[1]
          if self.map[dy][dx] != '#':
            move = ((dx, dy), op)
            locs.append(move)
        return locs

      tovisit = deque()
      visited = {}
      tovisit.append(((robot, ''), []))
      while tovisit:
        item, path = tovisit.popleft()
        x, y = item[0]
        visited[item] = path

        if self.at(x, y) == 'S':
          shelter = item
        else:
          npath = path + [item]
          moves = nbrs(x, y)
          for move in moves:
            if move in visited:
              if len(npath) < len(visited[move]):
                #shorter trip!
                tovisit.append(move, npath)
            else:
              tovisit.append((move, npath))
      #print(shelter, visited[shelter])
      if inclusive:
        return visited[shelter] + [shelter]
      else:
        return visited[shelter]

    def seek_shelter(self, robot, inclusive=False):
      def nbrs(x, y):
        locs = []
        for d in [(-1,0), (1, 0), (0, -1), (0, 1)]:
          dx = x + d[0]
          dy = y + d[1]
          if self.map[dy][dx] != '#':
            locs.append((dx, dy))
        return locs

      tovisit = deque()
      visited = {}
      tovisit.append((robot, []))
      while tovisit:
        loc, path = tovisit.popleft()
        x, y = loc
        visited[loc] = path

        if self.at(x, y) == 'S':
          shelter = (x, y)
        else:
          npath = path + [loc]
          moves = nbrs(x, y)
          for move in moves:
            if move in visited:
              if len(npath) < len(visited[move]):
                #shorter trip!
                tovisit.append(move, npath)
            else:
              tovisit.append((move, npath))
      #print(shelter, visited[shelter])
      if inclusive:
        return visited[shelter] + [shelter]
      else:
        return visited[shelter]

    def all_are_sheltered(self, robots):
      return all(map(lambda r: self.map[r[1]][r[0]] == 'S', robots))

    def _simple_seek_all(self):
      def generate_moves(robots):
        moves = []
        #for d in [(-1,0), (1, 0), (0, -1), (0, 1)]:
        for d in [(0, 1), (1, 0), (-1,0), (0, -1)]:
          moved = 0
          locs = []
          for r in robots:
            x, y = r
            dx = x + d[0]
            dy = y + d[1]
            if self.map[dy][dx] != '#':
              locs.append((dx, dy))
              moved +=1
            else:
              locs.append(r) #robot does not move
          if moved > 0:
            moves.append(locs)
        return moves

      total = 0
      robots = self.find_robots()
      tovisit = []
      heapq.heapify(tovisit)
      heapq.heappush(tovisit, (0, tuple(robots)))
      visited = {}

      while tovisit:
        dist, robots = heapq.heappop(tovisit)
        #print('Visiting', robots, '@', dist)
        visited[robots] = dist
        if self.all_are_sheltered(robots):
          return dist
        else:
          moves = generate_moves(robots)
          for move in moves:
            if tuple(move) not in visited:
              #we *should always reach state in shortest moves
              heapq.heappush(tovisit, (dist+1, move))
        
      return total

    def draw_paths(self, paths):
      for y in range(self.h):
        row = ""
        for x in range(self.w):
          ch = self.map[y][x]
          if (x,y) in paths:
            ch = Fore.GREEN + '*' + Fore.RESET
          row += (ch)
        print(row)

    def apply_op(self, robots, op):
      newpos = []
      delta = DELTAS[op]
      for robot in robots:
        x, y = robot
        dx, dy = x + delta[0], y + delta[1]
        if self.map[dy][dx] != '#':
          newpos.append((dx, dy))   
        else:
          newpos.append(robot) #robot does not move
      return tuple(newpos)

    def _common_seek_all(self):

      current = self.find_robots()
      cache = {}
      tovisit = []
      heapq.heapify(tovisit)
      heapq.heappush(tovisit, (0, tuple(current)))
      visited = {}
      shelters = self.find_shelters()
      found = None
      while tovisit:
        dist, current = heapq.heappop(tovisit)

        if dist > visited.get(current, float("inf")):
          continue

        visited[current] = dist

        if self.all_are_sheltered(current):
          return dist
          found = current
        else:
          #find the shortest paths for each robot from current
          paths = []
          for robot in current:
            if robot not in cache:
              cache[robot] = self.seek_shelter_delta(robot)
            paths.append(cache[robot])
          
          #sort paths in order long -> short
          opaths = sorted(paths, reverse=True)

          #print('Visiting', current, '@', dist)
          #allpaths = []
          #for path in opaths:
          #  for l in path:
          #    allpaths.append(l[0])
          #self.draw_paths(allpaths)
            
          for path in opaths:
            if len(path) > 1: #it is not at a shelter
              move = path[1] #0 is current loc
              op = move[1]
              option = self.apply_op(current, op)
              newdist = dist + 1
              if newdist < visited.get(option, float("inf")):
                visited[option] = newdist
                heapq.heappush(tovisit, (newdist, option))
      return visited[found]
    
    def _star_seek_all(self):
      def _a_h(robots, targets):
        dists = []
        for r in range(len(targets)):
          robot = robots[r]
          target = targets[r]
          x = abs(robot[0] - target[0])
          y = abs(robot[1] - target[1])
          dists.append(x+y)
        return max(dists)

      cache = {}
      g_score = defaultdict(lambda: sys.maxsize)
      f_score = defaultdict(lambda: sys.maxsize)
      start = tuple( self.find_robots() )
      targets = []
      for robot in start:
        result = self.seek_shelter(robot, inclusive=True)
        targets.append(result[-1])
      start_h = _a_h(start, targets)

      g_score[start] = 0
      f_score[start] = start_h

      pq = []
      heapq.heapify(pq)
      heapq.heappush(pq, (start_h, start))
      #paths = {}
      
      while pq:
        score, robots = heapq.heappop(pq)
        #print('Visiting:', score, robots)

        if tuple(targets) == robots:
          #print('Found', score, robots, g_score[robots], f_score[robots])
          return g_score[robots]

        #find the shortest paths for each robot from current
        paths = []
        for robot in robots:
          if robot not in cache:
            cache[robot] = self.seek_shelter_delta(robot)
          paths.append(cache[robot])
        
        #sort paths in order long -> short
        opaths = sorted(paths, reverse=True)

        for path in opaths:
          if len(path) > 1: #it is not at a shelter
            move = path[1] #0 is current loc
            op = move[1]
            option = self.apply_op(robots, op)
            g_s = g_score[robots] + 1
            a_h = _a_h(robots, targets)
            f_s = g_s + a_h

            if f_s < f_score[option]:
              g_score[option] = g_s
              f_score[option] = f_s
              heapq.heappush(pq, (f_s, option))





      pass

    def seek_all_shelters(self):
      return self._star_seek_all()
      #return self._common_seek_all()

  #end Region

  def __init__(self):
    self.regions = []

  def process(self, text):
    for region in text.split('\n\n'):
      chunk = region.strip('\n')
      region = self.Region()
      self.regions.append(region)
      region.process(chunk)

  def result1(self):
    total = 1
    for region in self.regions:
      print('*'*20)
      robots = region.find_robots()
      rtotal = 0
      for robot in robots:
        path = region.seek_shelter(robot)
        rtotal += len(path)
        print(robot, len(path))
      print(rtotal)
      total *= rtotal
    print('Total:', total)

  def result(self):
    total = 1
    for region in self.regions:
      rtotal = region.seek_all_shelters()
      print('*'*20)
      print(rtotal)
      total *= rtotal
    print('Total:', total)

if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
