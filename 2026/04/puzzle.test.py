import unittest
import puzzle as puz

class TestPuzzle(unittest.TestCase):

  def test_puzzle_parses_lines(self):
    puzzle = puz.Puzzle()
    puzzle.process("""rbgvrbgv
?gb
v??o???
""")

    self.assertEqual(puzzle.barcodes[0], 'rbgvrbgv')
    self.assertEqual(puzzle.barcodes[2], 'v??o???')

  def test_puzzle_finds_shortest_sequence_good(self):
    puzzle = puz.Puzzle()

    code = puzzle.shortest("rbrbrbrbrb")
    self.assertEqual(code, 'rb')

  def test_puzzle_finds_1_char_in_broken(self):
    puzzle = puz.Puzzle()

    code = puzzle.shortest("????v????")
    self.assertEqual(code, 'v')

  def test_puzzle_finds_0_char_in_broken(self):
    puzzle = puz.Puzzle()

    code = puzzle.shortest("????????")
    self.assertEqual(code, '?')

  def test_puzzle_finds_nchar_rotated(self):
    puzzle = puz.Puzzle()

    #                       gvbgvbgvbg
    code = puzzle.shortest("????vbg???")
    self.assertEqual(code, 'gvb')

  def test_puzzle_finds_missing_char_pattern(self):
    puzzle = puz.Puzzle()

    #                       ?vbg?vbg
    code = puzzle.shortest("??bg?v??")
    self.assertEqual(code, "?vbg")

  def test_puzzle_finds_interleaved_pattern(self):
    puzzle = puz.Puzzle()

    #                       o?yv?o?y
    code = puzzle.shortest("o??v???y")
    self.assertEqual(code, 'o?yv?')


  def test_puzzle_finds_interleaved_pattern2(self):
    puzzle = puz.Puzzle()

    code = puzzle.shortest("gbb??b?")
    self.assertEqual(code, 'gbb')

  def test_puzzle_finds_interleaved_pattern3(self):
    puzzle = puz.Puzzle()

    code = puzzle.shortest("?b??b?y")
    self.assertEqual(code,"yb?")

  def test_puzzle_finds_interleaved_pattern4(self):
    puzzle = puz.Puzzle()

    code = puzzle.shortest("??g??v?")
    self.assertEqual(code, 'gv')


if __name__ == '__main__':
    unittest.main(verbosity=2)
