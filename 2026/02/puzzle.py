import sys
from colorama import Fore

class Puzzle:
  def __init__(self):
    self.waypoints = []
    self.init_distances()

  def init_distances(self):
    self.distances = {}
    pattern = "roygbv"
    for ch in pattern:
      self.distances[ch] = {}
      idx = pattern.index(ch)
      rotpattern = pattern[idx+1:] + pattern[0:idx+1]
      #print(ch, rotpattern)
      for tch in pattern:
        if ch == tch:
          self.distances[ch][tch] = 6
        else:
          idx = rotpattern.index(tch)   
          #print(ch, tch, idx)
          self.distances[ch][tch] = idx+1


  def process(self, text):
    for line in text.split('\n'):
      self.process_line(line)

  def process_line(self, line):
    if line != '':
      for ch in line:
        self.waypoints.append(ch)

  def distance(self, loc, target):
    return self.distances[loc][target]

  def longest(self):
    order = "rvbgyo"
    waypoints = []
    for o in order:
      cnt = self.waypoints.count(o)
      #print(o,cnt)
      for i in range(0, cnt):
        waypoints.append(o)
    return waypoints

  def result1(self):
    distance = 0
    current = 'r'
    for waypoint in self.waypoints:
      dist = self.distance(current, waypoint)
      #print(current, '->', waypoint, '=', dist)
      current = waypoint
      distance += dist
    print('Travelled', distance)

  def result(self):
    waypoints = self.longest()
    print(''.join(self.waypoints), '->', ''.join(waypoints))
    distance = 0
    current = 'r'
    for waypoint in waypoints:
      dist = self.distance(current, waypoint)
      #print(current, '->', waypoint, '=', dist)
      current = waypoint
      distance += dist
    print('Travelled', distance)

if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
