# Crack 128 Big Numbers: Fastest Python Factorer

[![Bounty](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![Rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/upinhuy/crack-128-big-numbers-factorer/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![Reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/upinhuy/crack-128-big-numbers-factorer/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Pure-Python factorer for the [make.fun bounty](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb): factor up to 128 integers below 2^62 into primes, as fast as possible.

## How it works

`main.py` reads `/input/<id>.in` (line 1: N, then N integers) and writes
`/output/<id>.out` with one line per integer: its prime factors in
non-decreasing order, space-separated.

Speed strategy:

- Strip factors of 2 with bit operations.
- One primorial-gcd catches every prime factor below 1000 in a single
  C-level `math.gcd` instead of 168 trial divisions.
- Perfect-square shortcut via `math.isqrt` (prime powers factor fast).
- Deterministic Miller–Rabin for n < 2^64 (bases 2, 325, 9375, 28178,
  450775, 9780504, 1795265022) — exact, never fooled by pseudoprimes
  or Carmichael numbers.
- Brent's Pollard rho with batched gcd (every 128 steps) for the
  remaining hard semiprimes.
- Duplicate inputs are cached; everything is deterministic, so two
  runs write byte-identical output.

## Local check

```sh
python3.13 -P -s main.py   # with /input/<id>.in in place
```

All four public examples pass; a 90-number stress set (semiprimes of
two primes above 2^28, prime squares/cubes, pseudoprimes 2047 and
3215031751, Carmichael 561, smooth 2^61 and 3^39) verifies and runs in
~0.3 s on this machine.

## Referral

Try make.fun: https://make.fun/r/hv9zk8y5
