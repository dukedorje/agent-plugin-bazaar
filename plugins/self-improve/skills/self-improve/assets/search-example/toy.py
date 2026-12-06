"""A program with two knobs, for trying search.py.

--chunk sets the read size for hashing 8 MB (tiny chunks are slow).
--skip names setup steps to leave out. a and b are dead weight, c is free, and d writes
part of the output, so skipping it changes behavior and the check must catch that.
"""
import argparse
import hashlib
import time

STEPS = {"a": 0.030, "b": 0.015, "c": 0.0, "d": 0.005}

parser = argparse.ArgumentParser()
parser.add_argument("--chunk", type=int, default=64)
parser.add_argument("--skip", default="")
args = parser.parse_args()
skip = set(filter(None, args.skip.split(",")))

data = bytes(range(256)) * (8 * 1024 * 1024 // 256)
for name, seconds in STEPS.items():
    if name not in skip:
        time.sleep(seconds)
digest = hashlib.sha256()
for i in range(0, len(data), args.chunk):
    digest.update(data[i:i + args.chunk])
print("digest", digest.hexdigest())
if "d" not in skip:
    print("footer written by step d")
