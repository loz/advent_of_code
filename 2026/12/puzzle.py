import sys
from colorama import Fore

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
        

  def result(self):
    depth = 8
    print('Room Size:', self.rw, 'x', self.rh)
    size = pow(self.rh, depth+1)
    print('Recursive Size:', size)
    self.start = 'T'
    starts = []
    for y in range(size):
      _,_, cell = self.map_recursion(0,y, depth)
      if cell == '.':
        starts.append((0,y))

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
