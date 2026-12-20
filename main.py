"""Fastest Run-Length Encoder (Python 3.13, standard library only).

Reads the single <id>.in file in MAKEFUN_INPUT_DIR (fallback /input),
holding one line of lowercase letters, and writes its run-length
encoding (aaabbc -> a3b2c1) to <id>.out in MAKEFUN_OUTPUT_DIR
(fallback /output).

Method.  Adjacent-letter differences for the whole line come from one
big-int XOR: with x = int.from_bytes(s, 'little'), byte i of
x ^ (x >> 8) is s[i] ^ s[i+1], zero exactly where a run continues.
A three-window sample of that difference string estimates the repeat
density and picks between two paths, both mostly C-speed bulk work:

* Sparse repeats (most runs of length 1): interleave a '1' after
  every letter with slice assignment, then repair the few longer
  runs in place -- set the true count digit and zero-mark the
  surplus letter/count pairs -- and delete the marks with one
  translate.  With no repeats at all the interleaving is the answer.
* Dense repeats: interleave the letters with a boundary marker
  (',' where a run ends, NUL inside a run), split on the marker so
  each piece is one run in that interleaved form, and map every
  piece through a prebuilt table (26 letters x run lengths 1..32)
  to its encoding with map + join.  Runs longer than 32 -- detected
  by 32 consecutive zero differences -- are the only pieces the
  table misses; those few are filled in by index afterwards.

A trailing CR/LF is never encoded: the sparse path truncates it,
the dense path maps its piece to the empty string.
"""
import os

os.umask(18)
getenv = os.getenv
indir = getenv('MAKEFUN_INPUT_DIR', '/input')
name = os.listdir(indir)[0]
with open(indir + '/' + name, 'rb') as fh:
    s = fh.read()
n = len(s)
x = int.from_bytes(s, 'little')
d = (x ^ (x >> 8)).to_bytes(n, 'little') if n else b''

if n > 12288:
    repeats = (d[:4096].count(0) + d[n // 2 - 2048:n // 2 + 2048].count(0)
               + d[-4096:].count(0))
    sparse = repeats < 860  # repeat density under ~7%
else:
    sparse = d.count(0) * 14 < n

if sparse:
    buf = bytearray(2 * n)
    buf[::2] = s
    buf[1::2] = b'1' * n
    while n and s[n - 1] in (10, 13):
        n -= 1
    del buf[2 * n:]
    i = d.find(0)
    if i < 0 or i >= n - 1:
        out = bytes(buf)
    else:
        find = d.find
        while 0 <= i < n - 1:
            if d[i + 1]:
                # run of exactly 2
                buf[2 * i + 1] = 50
                buf[2 * i + 2] = 0
                buf[2 * i + 3] = 0
                i = find(0, i + 2)
            else:
                j = i + 2
                while j < n - 1 and not d[j]:
                    j += 1
                run = j - i + 1
                if run < 10:
                    buf[2 * i + 1] = 48 + run
                    buf[2 * i + 2:2 * j + 2] = b'\x00' * (2 * (j - i))
                else:
                    dig = str(run).encode()
                    buf[2 * i + 1:2 * i + 1 + len(dig)] = dig
                    buf[2 * i + 1 + len(dig):2 * j + 2] = \
                        b'\x00' * (2 * j + 1 - 2 * i - len(dig))
                i = find(0, j + 1)
        out = bytes(buf).translate(None, b'\x00')
else:
    table = {b'': b'', b'\n': b'', b'\r': b''}
    for c in b'abcdefghijklmnopqrstuvwxyz':
        piece = bytes([c])
        letter = piece
        for k in range(1, 33):
            table[piece] = letter + str(k).encode()
            piece += b'\x00' + letter
    buf = bytearray(2 * n)
    buf[::2] = s
    buf[1::2] = d.translate(b'\x00' + b',' * 255)
    pieces = bytes(buf).split(b',')
    if b'\x00' * 32 in d:
        mapped = list(map(table.get, pieces))
        i = 0
        while True:
            try:
                i = mapped.index(None, i)
            except ValueError:
                break
            piece = pieces[i]
            mapped[i] = piece[:1] + str((len(piece) + 1) // 2).encode()
            i += 1
        out = b''.join(mapped)
    else:
        out = b''.join(map(table.__getitem__, pieces))

with open(getenv('MAKEFUN_OUTPUT_DIR', '/output') + '/' + name[:-2] + 'out',
          'wb') as fh:
    fh.write(out)
