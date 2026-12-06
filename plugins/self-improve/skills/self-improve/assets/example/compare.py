import random
import subprocess
import sys

rng = random.Random(42)
inputs = [str(n) for n in [0, 1, 2, 99, 1000] + [rng.randrange(1000) for _ in range(30)]]
expected = subprocess.check_output([sys.executable, "original.py", *inputs])
lean = ["lean", "+leanprover/lean4:v4.35.0", "-DwarningAsError=true", "--run", "Squares.lean"]
modes = ["mutant"] if sys.argv[1:] == ["mutation"] else ["reference", "candidate"]
for mode in modes:
    observed = subprocess.check_output([*lean, mode, *inputs])
    if mode == "mutant":
        lines = observed.splitlines()
        if lines != [b"1" if n == "0" else value for n, value in zip(inputs, expected.splitlines())]:
            sys.exit("unexpected mutant result")
        if observed == expected:
            sys.exit("zero-input mutant survived")
    elif observed != expected:
        sys.exit(f"{mode} disagrees with original")
print(f"{len(inputs)} cases checked for {', '.join(modes)}")
