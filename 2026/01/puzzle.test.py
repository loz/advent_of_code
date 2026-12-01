import unittest
import puzzle as puz

class TestPuzzle(unittest.TestCase):

  def test_puzzle_parses_lines(self):
    puzzle = puz.Puzzle()
    puzzle.process("""
1
2
3
4
1
5
""")
    
    self.assertEqual(puzzle.count(1), 2)
    self.assertEqual(puzzle.count(2), 1)
    self.assertEqual(puzzle.count(5), 1)

if __name__ == '__main__':
    unittest.main(verbosity=2)
