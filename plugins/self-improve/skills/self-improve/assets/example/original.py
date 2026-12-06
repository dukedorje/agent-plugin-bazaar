"""Existing program, used as the oracle over nonnegative integers."""
import sys

for arg in sys.argv[1:]:
    print(sum(2 * i + 1 for i in range(int(arg))))
