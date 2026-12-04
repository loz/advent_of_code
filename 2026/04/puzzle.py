import sys
from colorama import Fore

class Puzzle:

  def __init__(self):
    self.barcodes = []

  def process(self, text):
    for line in text.split('\n'):
      self.process_line(line)

  def process_line(self, line):
    if line != '':
      self.barcodes.append(line)

  def match(self, barcode, pattern):
    for c in range(len(barcode)):
      if barcode[c] != '?' and barcode[c] != pattern[c]:
        return False
    return True

  def xor(self, a, b):
    newa = ""
    for c in range(len(a)):
      if a[c] == '?':
        newa += b[c]
      elif b[c] == '?':
        newa += a[c]
      elif a[c] == b[c]:
        newa += a[c]
      else:
        return (False, None)
    return(True, newa)

  def overlay(self, barcode, subcode, seen=[]):
    #print('Overlay')
    options = []
    slen = len(subcode)
    extcode = subcode + slen*'?'
    #print(barcode, subcode)
    #print('-----')
    for r in range(len(subcode)):
      #print(' ', subcode)
      #print('%', extcode)
      (ok, newcode) = self.xor(subcode, extcode)
      if ok:
        #print('=', newcode)
        if newcode not in seen:
          options.append(newcode)
      else:
        #print('  x-x-x-')
        pass
      #print()
      extcode = extcode[1:] + extcode[0]
    #print('Options', options)
    noptions = []
    for o in options:
      if o not in noptions:
        noptions.append(o)
        #otrim = o.strip('?')
        #if otrim.find('?') != -1:
        #  print('Recurring', noptions, o)
        #  roptions = self.overlay(barcode, o, noptions)
    noptions.append(subcode)
    return noptions

  def match_trim(self, barcode, trim):
    blen =len(barcode)
    seq=""
    matched = False
    #Build min sequences
    for ch in trim:
      seq += ch
      reps = int((blen / len(seq)) + 1)
      #Rotate sequence offsets
      for r in range(len(seq)):
        pattern = seq * reps
        matches = self.match(barcode, pattern)
        #print('<', seq, '> ->', pattern, '=>', matches)
        if matches:
          matched = True
          break
        seq = seq[1:]+seq[0]
      if matched:
        break
    if matched:
      return seq
    return None

  def fix_offset(self, barcode, code):
    matched, _ = self.xor(code, barcode)
    while not matched:
      code = code[1:] + code[0]
      matched, _ = self.xor(code, barcode)
    return code


  def shortest(self, barcode):
    trim = barcode.strip('?')
    #print(barcode, '->', trim, '@', offset)
    if len(trim) == 1:
      return trim
    elif len(trim) == 0:
      return '?'
    elif trim.find('?') != -1:
      options = self.overlay(barcode, trim)
      #print(options)
      omin = len(trim)
      short = trim
      for o in options:
        omatch = self.match_trim(barcode, o)
        if omatch != None and len(omatch) < omin:
          omin = len(omatch)
          short = omatch
      return self.fix_offset(barcode, short)
    else:
      match = self.match_trim(barcode, trim) 
      return self.fix_offset(barcode, match)

  def result(self):
    total = 0
    for code in self.barcodes:
      pattern = self.shortest(code)
      print(code, pattern, len(pattern))
      total += len(pattern)
    print('Total Cost', total)


if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
