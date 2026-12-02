import unittest
import puzzle as puz

class TestPuzzle(unittest.TestCase):

  def test_puzzle_parses_lines(self):
    puzzle = puz.Puzzle()
    puzzle.process("""roybboybboyv
""")
    self.assertEqual(puzzle.waypoints[0], 'r')
    self.assertEqual(puzzle.waypoints[2], 'y')
    self.assertEqual(puzzle.waypoints[4], 'b')
    self.assertEqual(puzzle.waypoints[11], 'v')

  def test_puzzle_calculates_distance_to_color(self):
    puzzle = puz.Puzzle()
    puzzle.process("""roybboybboyv
""")

    #roygbvroygbv....

    distance = puzzle.distance('r','b')
    self.assertEqual(distance, 4)

    distance = puzzle.distance('v','o')
    self.assertEqual(distance, 2)

if __name__ == '__main__':
    unittest.main(verbosity=2)
