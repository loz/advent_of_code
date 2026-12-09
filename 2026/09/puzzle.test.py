import unittest
import puzzle as puz

class TestPuzzle(unittest.TestCase):

  def test_puzzle_parses_lines(self):
    puzzle = puz.Puzzle()
    puzzle.process("""F.#..
.....
F...J
L.#..
""")
  
    self.assertEqual(puzzle.trace_at(0,0), 'F')
    self.assertEqual(puzzle.trace_at(2,3), '#')
    self.assertEqual(puzzle.trace_at(4,3), '.')

  def test_candidates_tr_F(self):
    puzzle = puz.Puzzle()
    puzzle.process("""F.#..
.....
F...J
L.#..
""")

    candidates = puzzle.candidates(0,0)
    self.assertEqual(candidates, ['F'])
    
  def test_candidates_tl_7(self):
    puzzle = puz.Puzzle()
    puzzle.process("""F.#..
.....
F...J
L.#..
""")

    candidates = puzzle.candidates(4,0)
    self.assertEqual(candidates, ['7'])

  def test_candidates_br_L(self):
    puzzle = puz.Puzzle()
    puzzle.process("""F.#..
.....
F...J
L.#..
""")

    candidates = puzzle.candidates(0,3)
    self.assertEqual(candidates, ['L'])
    
  def test_candidates_right_to_trace(self):
    puzzle = puz.Puzzle()
    puzzle.process("""..-.
....
....
""")

    candidates = set(puzzle.candidates(1,0))
    self.assertEqual(candidates, set(['F', '-']))

  def test_candidates_left_to_trace(self):
    puzzle = puz.Puzzle()
    puzzle.process(""".-..
....
....
""")

    candidates = set(puzzle.candidates(2,0))
    self.assertEqual(candidates, set(['-', '7']))

  def test_candidates_down_to_trace(self):
    puzzle = puz.Puzzle()
    puzzle.process("""....
....
|...
""")

    candidates = set(puzzle.candidates(0,1))
    self.assertEqual(candidates, set(['|', 'F']))

  def test_candidates_up_to_trace(self):
    puzzle = puz.Puzzle()
    puzzle.process("""....
|...
....
....
""")

    candidates = set(puzzle.candidates(0,2))
    self.assertEqual(candidates, set(['|', 'L']))

if __name__ == '__main__':
    unittest.main(verbosity=2)
