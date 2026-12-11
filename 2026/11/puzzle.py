import sys
from colorama import Fore

class Puzzle:

  def __init__(self):
    self.instructions = []

  def process(self, text):
    text = text.strip()
    for line in text.split('\n'):
      self.process_line(line)

  def process_line(self, line):
    if line != '':
      _, right = line.split(' = ')
      if right.find('if') != -1:
        left, right = right.split(' if ')
        val, op = self.process_op(left)
        v2, cmp = self.process_op(right)
        self.instructions.append((val, op, (v2, cmp)))
      else:
        val, op = self.process_op(right)
        self.instructions.append((val, op, None))

  def process_op(self, code):
    a, op, b = code.split(' ')
    if a == 'acc':
      return (int(b), op)
    else:
      return (int(a), op)

  def execute(self, init):
    def apply_op(acc, val, op):
      if op == '+':
        return acc + val
      elif op == '-':
        return val - acc
      else:
        raise 'Not Implemented'

    def eval_cond(acc, cond):
      val, op = cond
      if op == '<':
        return acc < val
      elif op == '>':
        return acc > val
      else:
        raise 'Not Implemented'

    #print('*'*20)
    acc = init
    for i in self.instructions:
      nacc = acc
      val, op, cond = i
      if cond:
        if eval_cond(acc, cond):
          nacc = apply_op(acc, val, op)
      else:
        nacc = apply_op(acc, val, op)
      #print(acc, i, nacc)
      acc = nacc
    return acc

  def reverse_execute(self, n):
    def eval_cond(acc, cond):
      val, op = cond
      if op == '<':
        return acc < val
      elif op == '>':
        return acc > val
      else:
        raise 'Not Implemented'

    def _invert_op(acc, val, op):
      if op == '+':
        # X + val = acc
        # X       = acc - val
        return acc - val
      else:
        # val - X = acc
        #     - X = acc - val
        #       X = - (acc - val)
        #       X =   -acc + val)
        #       X = val - acc
        return val - acc
      
    def _invert_cond(acc, val, op, cond):
      results = []
      nacc = _invert_op(acc, val, op)
      # If the pre-result matched condition
      #    we have a valid precursor
      if eval_cond(nacc, cond):
        results.append(nacc)
      # If our existing number does not math
      #    we would have passed through
      #    (if it would have applied, we have above)
      if not eval_cond(acc, cond):
        results.append(acc)

      return results

    def _invert(acc, instruction):
      val, op, cond = instruction
      if cond:
        return _invert_cond(acc, val, op, cond)
      else:
        return [_invert_op(acc, val, op)]

    index = len(self.instructions)-1

    tovisit = [(n, index)]
    visited = {}
    answers = {}
    while tovisit:
      acc, index = tovisit.pop()
 
      instruction = self.instructions[index]

      inputs = _invert(acc, instruction)
      if index == 0:
        for iv in inputs:
          #visited[(iv, 0)] = True #Answer found
          answers[iv] = True
      else:
        for iv in inputs:
          nidx = index-1
          if (iv, nidx) not in visited:
            visited[(iv,nidx)] = True
            tovisit.append((iv, nidx))
    return len(answers)

  def gen_intervals(self):

    def map_comparitor(interval, val, op, cond):
      mapped = []
      (lwr, upr), (sgn, offset) = interval
      cvalue, cop = cond

      if sgn == 1:
        threshold = cvalue - offset
        n_cop = cop
      else:
        threshold = offset - cvalue
        n_cop = '>' if cop == '<' else '<'
      
      
      if n_cop == '>':
        threshold = threshold + 1
        f = (lwr, min(upr, threshold))
        t = (max(lwr, threshold), upr)
      else:
        t = (lwr, min(upr, threshold))
        f = (max(lwr, threshold), upr)

      if f[0] < f[1]:
        mapped.append( (f, (sgn, offset)) )
      
      if t[0] < t[1]:
        if op == '+':
           mapped.append( (t, (sgn, offset + val)) )
        else:
           mapped.append( (t, (-1*sgn, val - offset)) )

      return mapped

    def map_intervals(intervals, instruction):
      mapped = []
      val, op, cond = instruction
      if cond:
        cvalue, cop = cond
        for interval in intervals:
          newintervals = map_comparitor(interval, val, op, cond)
          for n in newintervals:
            mapped.append(n)
      else:
        for interval in intervals:
          (lwr, upr), (sgn, offset) = interval
          if op == '+':
            mapped.append( ((lwr, upr), (sgn, offset + val)) )
          else:
            mapped.append( ((lwr, upr), (-1*sgn, val - offset)) )
      return mapped

    def compact(intervals):
      print('*'*10, 'compact')
      intervals = sorted(
        set(intervals),
        key=lambda p: (p[1][0], p[1][1], p[0][0])
      )
      compacted = []
      for i in intervals:
        if compacted:
          (lwr, upr), transform = i
          (plwr, pupr), ptransform = compacted[-1]
          if transform == ptransform and lwr <= pupr:
            merged = ( (plwr, max(pupr, upr)), transform )
            compacted[-1] = merged
          else:
            compacted.append(i)
        else:
          compacted.append(i)

      return compacted

    interval = (float("-inf"), float("+inf"))
    iresult = (1, 0)

    intervals = [(interval, iresult)]
    icount = len(self.instructions)
    for i in range(icount):
      instruction = self.instructions[i]
      print(i+1, 'of', icount, ':', instruction, len(intervals))
      intervals = map_intervals(intervals, instruction)
      intervals = compact(intervals)
    return intervals

  def interval_execute(self, n):
    intervals = self.gen_intervals()
    print(len(intervals), 'intervals')
    values = {}
    for i in intervals:
      (lwr, upr), (sgn, offset) = i
      v = (n - offset) // sgn
      if v >= lwr and v<upr:
        values[v] = True
    return(len(values))

  def result1(self):
    answer = self.execute(2026)
    print('Answer:', answer)

  def result(self):
    answers = self.interval_execute(2026)
    print('Answers:', answers)

if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
