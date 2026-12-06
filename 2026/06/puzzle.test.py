import unittest
import puzzle as puz

class TestPuzzle(unittest.TestCase):

  def test_puzzle_parses_lines(self):
    puzzle = puz.Puzzle()
    puzzle.process("""1-2,4
2-3
2-5
3-6
4-5,7
8-5,7,9
5-6
4-6
9-6
""")

    self.assertEqual(puzzle.nodes[9], set([6,8]))
    self.assertEqual(puzzle.nodes[1], set([2,4]))
    self.assertEqual(puzzle.nodes[5], set([2,4,6,8]))

if __name__ == '__main__':
    unittest.main(verbosity=2)
