import unittest
import puzzle as puz

class TestPuzzle(unittest.TestCase):

  def test_puzzle_parses_lines(self):
    puzzle = puz.Puzzle()
    puzzle.process("""Room "a":

bba
abb
bba

###
...
###


Room "b":

aaa
aaa
aaa

#.#
...
#.#
""")


    self.assertEqual(len(puzzle.rooms), 2)
    
    a = puzzle.get_room('a')
    b = puzzle.get_room('b')
    
    self.assertEqual(a.recursive_at(0,0), 'b')
    self.assertEqual(a.recursive_at(0,1), 'a')
    self.assertEqual(b.mundane_at(1,0), '.')
    self.assertEqual(b.mundane_at(2,2), '#')


if __name__ == '__main__':
    unittest.main(verbosity=2)
