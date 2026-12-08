import unittest
import puzzle as puz

class TestPuzzle(unittest.TestCase):

  def test_puzzle_parses_lines(self):
    puzzle = puz.Puzzle()
    puzzle.process("""Seed: abc
Password start: 10
Password length: 6
""")

    self.assertEqual(puzzle.seed, 'abc')
    self.assertEqual(puzzle.start, 10)
    self.assertEqual(puzzle.length, 6)

  def test_puzzle_generates_password(self):
    puzzle=puz.Puzzle()
    puzzle.seed='abc'
    puzzle.start = 10
    puzzle.length = 6

    password = puzzle.generate()
    """
    00:abc
    01:abca
    02:abcacb
    03:abcacbcac
    04:abcacbcaccbca
    05:abcacbcaccbcacacbc
       .........^^^^^^
    """
    self.assertEqual(password, 'cbcaca')

  def test_backtrack(self):
    puzzle=puz.Puzzle()
    puzzle.seed='abc'
    puzzle.start = 10
    puzzle.length = 6

    self.assertEqual(puzzle.backtrack(4), 'a')
    self.assertEqual(puzzle.backtrack(10), 'c')
    self.assertEqual(puzzle.backtrack(18), 'c')
    self.assertEqual(puzzle.backtrack(15), 'a')
    

if __name__ == '__main__':
    unittest.main(verbosity=2)
