import unittest
import puzzle as puz

class TestPuzzle(unittest.TestCase):

  def test_puzzle_parses_lines(self):
    puzzle = puz.Puzzle()
    puzzle.process("""acc = acc + 10
acc = 20 - acc
acc = acc + 10 if acc < 0
acc = acc + 5
acc = 20 - acc if acc > 3
""")

    self.assertEqual(puzzle.instructions[0], (10, '+', None))
    self.assertEqual(puzzle.instructions[1], (20, '-', None))
    self.assertEqual(puzzle.instructions[2], (10, '+', (0, '<')))
    self.assertEqual(puzzle.instructions[3], (5, '+', None))
    self.assertEqual(puzzle.instructions[4], (20, '-', (3, '>')))

  def test_puzzle_executes_code(self):
    puzzle = puz.Puzzle()
    puzzle.process("""acc = acc + 10
acc = 20 - acc
acc = acc + 200 if acc < 0
acc = acc + 5
acc = 1000 - acc if acc > 50
""")

    result = puzzle.execute(0)
    self.assertEqual(result,  ((20-10)+5))

    result = puzzle.execute(100)
    self.assertEqual(result, 1000-(20-(100+10)+200+5) )

if __name__ == '__main__':
    unittest.main(verbosity=2)
