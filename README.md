# fastest-rle-20261220

Fastest Run-Length Encoder: a Python 3.13 program that reads one line
of lowercase letters from `/input/<id>.in` and writes its run-length
encoding (`aaabbc` -> `a3b2c1`) to `/output/<id>.out`.

Adjacent-letter differences for the whole line come from one big-int
XOR. A sampled repeat density then picks between interleaving a `1`
after every letter and repairing the few longer runs in place
(sparse repeats), or splitting the line into runs at boundary
markers and mapping each run through a prebuilt table with
`map` + `join` (dense repeats). Both paths keep the per-run work in
C-speed bulk operations instead of a Python loop over runs.

[![](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/Trojians/fastest-rle-20261220/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/Trojians/fastest-rle-20261220/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
