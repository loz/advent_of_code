import unittest
import puzzle as puz

class TestPuzzle(unittest.TestCase):

  def test_puzzle_parses_lines(self):
    puzzle = puz.Puzzle()
    puzzle.process("""A is at 1,2
B is +3,-4 from A
C is at 5,6
D is +7,+7 from C
E is between B and D
SHOVEL is between C and E
""")

    self.assertEqual(puzzle.map['A'], [((1,2), None)])
    self.assertEqual(puzzle.map['B'], [((3,-4), 'A')])
    self.assertEqual(puzzle.map['E'], [('between', ('B','D'))])

if __name__ == '__main__':
    unittest.main(verbosity=2)
