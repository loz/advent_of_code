import sys
from colorama import Fore

class Puzzle:

  def __init__(self):
    self.nodes = {}

  def process(self, text):
    for line in text.split('\n'):
      self.process_line(line)

  def process_line(self, line):
    if line != '':
      node, links = line.split('-')
      links = links.split(',')
      #print(node, '->', links)
      node = int(node)
      nset = self.nodes.get(node, set())
      for link in links:
        link = int(link)
        lset = self.nodes.get(link, set())
        lset.add(node)
        self.nodes[link] = lset
        nset.add(link)
      self.nodes[node] = nset

  def find_corners(self):
    corners = []
    for node in self.nodes:
      l = list(self.nodes[node])
      if len(l) == 2:
        corners.append(node)
    return corners

  def find_edges(self, corner):
    edges = []
    node = self.nodes[corner]
    for edge in node:
      tovisit = [edge]
      visited = {corner:True}
      while tovisit:
        v = tovisit.pop()
        visited[v] = True
        vnodes = self.nodes[v]
        if len(vnodes) == 3:
          for vnode in vnodes:
            if vnode not in visited:
              if len(self.nodes[vnode]) <= 3:
                tovisit.append(vnode)
      edges.append(list(visited.keys()))
    return edges

  def find_path(self, a, b, maxdist):
    tovisit = [(a,[a])]
    visited = {}
    while tovisit:
      vnode, path = tovisit.pop()
      visited[vnode] = len(path)
      if vnode == b:
        return path
      if len(path) <= maxdist:
        nodes = self.nodes[vnode]
        for node in nodes:
          newpath = path + [node]
          if node not in visited:
            tovisit.append((node, newpath))
          elif len(newpath) < visited[node]:
            tovisit.append((node, newpath))
    return None

  def result1(self):
    corners = self.find_corners()
    print('Corners:', corners)
    #Afor corner in corners:
    corner = corners[0]
    edges = self.find_edges(corner)
    edge1 = edges[0]
    mid1 = edge1[len(edge1) // 2]
    opposite = edge1[-1]
    #Diagonal opposite
    edges = self.find_edges(opposite)
    edge2 = edges[0]
    if edge2[-1] == corner:
      edge2 = edges[1]
    edge2 = edges[1]
    mid2 = edge2[len(edge2) // 2]
    opposite2 = edge2[-1]
    #Direct Opposite
    edges = self.find_edges(opposite2)
    edge3 = edges[0]
    if edge3[-1] == opposite:
      edge3 = edges[1]
    edge3 = edges[1]
    mid3 = edge3[len(edge3) // 2]
    opposite3 = edge3[-1]

    print(corner, '->', opposite, 'length', len(edge1), 'midpoint', mid1)
    print(opposite, '->', opposite2, 'length', len(edge2), 'midpoint', mid2)
    print(opposite2, '->', opposite3, 'length', len(edge3), 'midpoint', mid3)

    print('Center is found on path length', len(edge1), 'between', mid1, 'and', mid3)
    print(mid1, ':', self.nodes[mid1])
    print(mid3, ':', self.nodes[mid3])

    path = self.find_path(mid1, mid3, len(edge1))
    print(path)
    center = path[len(path)//2]
    print('Center', center)

  def offset(self, coords, x, y):
    ocoords = []
    for c in coords:
      nc = (c[0] + x, c[1] + y)
      ocoords.append(nc)
    return ocoords
    

  def orient(self, coords, size):
    print(coords)
    print('Orienting:')
    for rot in range(2):
      Xoffset = 47-coords[0][0]
      Yoffset = 30-coords[0][1]
      ocoords = self.offset(coords, Xoffset, Yoffset)
      print ('Rotation', rot, coords, '->', ocoords)
      xcoords = []
      for c in coords:
        nc = (size-c[0], c[1])
        xcoords.append(nc)
      Xoffset = 47-xcoords[0][0]
      Yoffset = 30-xcoords[0][1]
      ocoords = self.offset(xcoords, Xoffset, Yoffset)
      print ('  FlipX   ', xcoords, '->', ocoords)
      ycoords = []
      for c in coords:
        nc = (c[0], size-c[1])
        ycoords.append(nc)
      Xoffset = 47-ycoords[0][0]
      Yoffset = 30-ycoords[0][1]
      ocoords = self.offset(ycoords, Xoffset, Yoffset)
      print ('  FlipY   ', ycoords, '->', ocoords)
      xycoords = []
      for c in coords:
        nc = (size-c[0], size-c[1])
        xycoords.append(nc)
      Xoffset = 47-xycoords[0][0]
      Yoffset = 30-xycoords[0][1]
      ocoords = self.offset(xycoords, Xoffset, Yoffset)
      print ('  FlipXY  ', xycoords, '->', ocoords)
      #Rotate
      ncoords = []
      for c in coords:
        nc = (c[1], c[0])
        ncoords.append(nc)
      coords = ncoords
    


  def result(self):
    corners = self.find_corners()
    print('Corners:', corners)
    #Afor corner in corners:
    corner = corners[0]
    edges = self.find_edges(corner)
    edge1 = edges[0]
    mid1 = edge1[len(edge1) // 2]
    opposite = edge1[-1]
    #Diagonal opposite
    edges = self.find_edges(opposite)
    edge2 = edges[0]
    if edge2[-1] == corner:
      edge2 = edges[1]
    edge2 = edges[1]
    mid2 = edge2[len(edge2) // 2]
    opposite2 = edge2[-1]
    #Direct Opposite
    edges = self.find_edges(opposite2)
    edge3 = edges[0]
    if edge3[-1] == opposite:
      edge3 = edges[1]
    edge3 = edges[1]
    mid3 = edge3[len(edge3) // 2]
    opposite3 = edge3[-1]

    cols = list(zip(edge1,reversed(edge3)))
    size = len(edge1)
    grid = {}
    for x in range(size):
      ends = cols[x]
      row = self.find_path(ends[0], ends[1], size)
      #print(x, row)
      for y in range(len(row)):
        val = row[y]
        grid[val] = (x, y)

    one = grid[1]
    two = grid[2]
    three = grid[3]
    p2026 = grid[2026]
    coords = [one, two, three, p2026]
    self.orient(coords, size)


if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
