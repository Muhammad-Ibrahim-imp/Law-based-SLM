"""Where do two same-size files differ? Usage: python byte_diff.py A B"""
import sys

import numpy as np

a = np.memmap(sys.argv[1], dtype=np.uint8, mode="r")
b = np.memmap(sys.argv[2], dtype=np.uint8, mode="r")
assert a.size == b.size, (a.size, b.size)
chunk, total, first, last, spans = 1 << 26, 0, None, None, []
for s in range(0, a.size, chunk):
    d = np.flatnonzero(a[s:s + chunk] != b[s:s + chunk])
    if d.size:
        total += d.size
        first = s + d[0] if first is None else first
        last = s + d[-1]
        spans.append((s // chunk, int(d.size)))
print("differing bytes", total, "of", a.size, "first", first, "last", last)
print("per 64MiB chunk (index, count):", spans[:40])
