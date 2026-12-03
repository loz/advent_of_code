import unittest
import puzzle as puz

class TestPuzzle(unittest.TestCase):

  def test_puzzle_parses_lines(self):
    puzzle = puz.Puzzle()
    puzzle.process("""#..
..#
.#.
""")
    self.assertEqual(puzzle.at(0,0), '#')
    self.assertEqual(puzzle.at(1,0), '.')
    self.assertEqual(puzzle.at(2,1), '#')

  def test_count_squares_counts_no_squares(self):
    puzzle = puz.Puzzle()
    puzzle.process("""#.#
..#
#..
""")
    count = puzzle.count_squares()
    self.assertEqual(count, 0)

  def test_count_squares_counts_max_corners(self):
    puzzle = puz.Puzzle()
    puzzle.process("""#.#
..#
#.#
""")
    count = puzzle.count_squares()
    self.assertEqual(count, 1)

  def test_count_rotations_does_not_count_90(self):
    puzzle = puz.Puzzle()
    puzzle.process("""....
.##.
.##.
....
""")
    count = puzzle.count_rotations()
    self.assertEqual(count, 0)

  def test_count_rotations_counts_rotations(self):
    puzzle = puz.Puzzle()
    puzzle.process(""".#...
#.#.
.#..
....
""")
    count = puzzle.count_rotations()
    self.assertEqual(count, 1)
    

if __name__ == '__main__':
    unittest.main(verbosity=2)
