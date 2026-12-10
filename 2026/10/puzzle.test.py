import unittest
import puzzle as puz

class TestPuzzle(unittest.TestCase):

  def test_puzzle_parses_lines(self):
    puzzle = puz.Puzzle()
    puzzle.process("""#####
#@..#
#..S#
#####

######
#@#.S#
#.#.##
#....#
######
""")


    self.assertEqual(len(puzzle.regions), 2)
    region = puzzle.regions[0]
    self.assertEqual(region.w, 5)
    self.assertEqual(region.h, 4)
    
    self.assertEqual(region.at(1,1), '@')
    self.assertEqual(region.at(3,2), 'S')

  def test_region_finds_landmarks(self):
    puzzle = puz.Puzzle()
    puzzle.process("""#####
#@..#
#..S#
#####

######
#@#.S#
#.#.##
#....#
######
""")


    region = puzzle.regions[1]

    robots = region.find_robots()
    shelters = region.find_shelters()

    self.assertEqual(robots, [(1,1)])
    self.assertEqual(shelters, [(4,1)])

if __name__ == '__main__':
    unittest.main(verbosity=2)
