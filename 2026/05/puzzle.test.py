import unittest
import puzzle as puz

class TestPuzzle(unittest.TestCase):

  def test_puzzle_parses_lines(self):
    puzzle = puz.Puzzle()
    puzzle.process("""[1] [*2] [/3] [4->5] [oct] [bksp]
""")

    self.assertEqual(puzzle.instructions[0], ('push', 1))
    self.assertEqual(puzzle.instructions[1], ('mul', 2))
    self.assertEqual(puzzle.instructions[2], ('div', 3))
    self.assertEqual(puzzle.instructions[3], ('rep', (4,5)))
    self.assertEqual(puzzle.instructions[4], ('oct', None))
    self.assertEqual(puzzle.instructions[5], ('bksp', None))

  def test_compute_pushes(self):
    puzzle = puz.Puzzle()

    state = 0
    state = puzzle.compute(state, ('push', 1))
    self.assertEqual(state, 1)

    state = puzzle.compute(state, ('push', 1))
    self.assertEqual(state, 11)

  def test_compute_muls(self):
    puzzle = puz.Puzzle()

    state = 2
    state = puzzle.compute(state, ('mul', 3))
    self.assertEqual(state, 6)

    state = puzzle.compute(state, ('mul', 2))
    self.assertEqual(state, 12)

  def test_compute_divs(self):
    puzzle = puz.Puzzle()

    state = 9
    state = puzzle.compute(state, ('div', 3))
    self.assertEqual(state, 3)

    state = puzzle.compute(state, ('div', 2))
    self.assertEqual(state, 1)

  def test_compute_rep(self):
    puzzle = puz.Puzzle()

    state = 1234
    state = puzzle.compute(state, ('rep', (2,5)))
    self.assertEqual(state, 1534)

    state = puzzle.compute(state, ('rep', (3,5)))
    self.assertEqual(state, 1554)

    state = puzzle.compute(state, ('rep', (5,6)))
    self.assertEqual(state, 1664)

  def test_compute_oct(self):
    puzzle = puz.Puzzle()

    state = 456
    state = puzzle.compute(state, ('oct', None))
    self.assertEqual(state, 710)

    state = puzzle.compute(state, ('oct', None))
    self.assertEqual(state, 1306)

  def test_compute_bksp(self):
    puzzle = puz.Puzzle()

    state = 456
    state = puzzle.compute(state, ('bksp', None))
    self.assertEqual(state, 45)

    state = puzzle.compute(state, ('bksp', None))
    self.assertEqual(state, 4)

if __name__ == '__main__':
    unittest.main(verbosity=2)
