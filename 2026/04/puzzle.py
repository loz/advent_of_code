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

  def try_stem(self, barcode, stem):
    count = len(barcode) // len(stem) + 1
    pattern = stem * count
    return self.match(barcode, pattern)

  def stem(self, barcode, stem, letters):
    #print ('Stemming', barcode, ':', stem, 'with', letters)
    if len(stem) == len(barcode):
      return stem
    l = len(stem)
    letter = barcode[l]
    if letter != '?':
      newstem = stem + letter
      if self.try_stem(barcode, newstem):
        return newstem
      else:
        return self.stem(barcode, newstem, letters)
    else:
      options = []
      for letter in letters:
        newstem = stem + letter
        if self.try_stem(barcode, newstem):
          options.append(newstem)
        else:
          options.append(self.stem(barcode, newstem, letters))
      shortest = options[0]
      for o in options:
        if len(o) < len(shortest):
          shortest = o
      return shortest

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
      return self.stem(barcode, "", letters)

        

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
