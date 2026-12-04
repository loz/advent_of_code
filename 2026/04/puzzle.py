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

  def next_char(self, barcode, position):
    for p in range(position, len(barcode)):
      if barcode[p] != '?':
        return p
    return len(barcode)

  def resolve(self, barcode, stem):
    pos = 0
    chars = list(stem)
    #print('Resolve')
    #print(' ', stem)
    #print('&', barcode)
    for ch in barcode:
      sch = chars[pos]
      if sch == '?':
        #print('$', sch, ch)
        chars[pos] = ch
      elif ch == '?':
        pass
      elif sch == ch:
        pass
      else:
        return False
      pos += 1
      pos = pos % len(stem)
      #print('>', ''.join(chars), pos)
    return ''.join(chars)

    
  def search(self, barcode):
    #print('Search')
    pos = self.next_char(barcode, 0)
    found = False
    while not found:
    #for i in range(3):
      stem = barcode[0:pos+1]
      #print(barcode, ':>', stem, pos)
      rstem = self.resolve(barcode, stem)
      if rstem:
        #print(rstem)
        return rstem
      else:
        #print('Nope')
        #pos = self.next_char(barcode, pos+1)
        pos += 1
      if len(stem) == len(barcode):
        return False

  def shortest(self, barcode):
    letters = []
    for ch in barcode:
      if ch != '?' and ch not in letters:
        letters.append(ch)
    if len(letters) == 0:
      return '?'
    elif len(letters) == 1:
      return letters[0]
    else:
      return self.search(barcode)

  def result1(self):
    total = 0
    for code in self.barcodes:
      pattern = self.shortest(code)
      print(code, pattern, len(pattern))
      total += len(pattern)
    print('Total Cost', total)

  def result(self):
    barcode = "".join(self.barcodes)
    pattern = self.shortest(barcode)
    print(pattern)
    print("Pattern Length:", len(pattern))

if __name__ == '__main__':
  puz = Puzzle()
  inputfile = 'input'
  if len(sys.argv) == 2:
    inputfile = sys.argv[1]
  print(Fore.GREEN + 'Processing:' + Fore.YELLOW + inputfile + Fore.RESET + '...')
  inp = open(inputfile, 'r').read()
  puz.process(inp)
  puz.result()
