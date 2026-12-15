# Crack 128 Big Numbers: Fastest Python Factorer
# Pure-Python factorer for up to 128 integers < 2**62.
# Strategy: strip 2s by bit ops, one primorial-gcd to catch every prime
# factor below 1000, a perfect-square shortcut, deterministic
# Miller-Rabin for < 2**64 (bases 2, 325, 9375, 28178, 450775,
# 9780504, 1795265022), and Brent Pollard rho with batched gcd.
# Fully deterministic: fixed seeds, no randomness, no I/O besides
# /input/<id>.in -> /output/<id>.out. Duplicate inputs are cached.
import os
import sys
from math import gcd, isqrt

_SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59,
          61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127,
          131, 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193,
          197, 199, 211, 223, 227, 229, 233, 239, 241, 251, 257, 263, 269,
          271, 277, 281, 283, 293, 307, 311, 313, 317, 331, 337, 347, 349,
          353, 359, 367, 373, 379, 383, 389, 397, 401, 409, 419, 421, 431,
          433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503,
          509, 521, 523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599,
          601, 607, 613, 617, 619, 631, 641, 643, 647, 653, 659, 661, 673,
          677, 683, 691, 701, 709, 719, 727, 733, 739, 743, 751, 757, 761,
          769, 773, 787, 797, 809, 811, 821, 823, 827, 829, 839, 853, 857,
          859, 863, 877, 881, 883, 887, 907, 911, 919, 929, 937, 941, 947,
          953, 967, 971, 977, 983, 991, 997)
# Product of the odd primes below 1000 (2 handled by bit ops).
_PRIMORIAL = 1
for _p in _SMALL[1:]:
    _PRIMORIAL *= _p
# Deterministic Miller-Rabin bases for n < 2**64.
_MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
# After small factors are gone, a remainder below 1009**2 is prime.
_SMALL_SQ = 1009 * 1009


def _is_prime(n):
    if n < 2:
        return False
    for p in _SMALL[:15]:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while not d & 1:
        d >>= 1
        s += 1
    for a in _MR_BASES:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n):
    # Brent's Pollard rho; n composite, not a perfect square, no small
    # factor. Deterministic: fixed starts, c increments on failure.
    if n % 2 == 0:
        return 2
    c = 1
    y = 2
    while True:
        g = 1
        r = 1
        q = 1
        x = y
        ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = r - k if r - k < 128 else 128
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y if x >= y else y - x) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys if x >= ys else ys - x, n)
            if g == n:
                c += 1
                y = 2 + c
                continue
        return g


_CACHE = {}


def _factor_into(n, out):
    # Iterative factorisation; appends prime factors of n to out.
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        # Strip 2s with bit ops.
        if not m & 1:
            low = m & -m
            k = low.bit_length() - 1
            out.extend([2] * k)
            m //= low
            if m == 1:
                continue
        # One gcd against the primorial catches every prime factor < 1000.
        g = gcd(m, _PRIMORIAL)
        if g > 1:
            gg = g
            for p in _SMALL[1:]:
                if p * p > gg:
                    break
                if gg % p == 0:
                    while m % p == 0:
                        out.append(p)
                        m //= p
                    while gg % p == 0:
                        gg //= p
                    if gg == 1:
                        break
            if gg > 1:
                # gg is a prime in [1009..] left over (p*p > gg break).
                while m % gg == 0:
                    out.append(gg)
                    m //= gg
            if m == 1:
                continue
        if m < _SMALL_SQ:
            # No factor below 1000 and below 1009**2: m is prime.
            out.append(m)
            continue
        # Perfect-square shortcut (prime powers test loves p**2).
        r = isqrt(m)
        if r * r == m:
            stack.append(r)
            stack.append(r)
            continue
        if _is_prime(m):
            out.append(m)
            continue
        d = _rho(m)
        stack.append(d)
        stack.append(m // d)


def factor(n):
    f = _CACHE.get(n)
    if f is None:
        out = []
        _factor_into(n, out)
        out.sort()
        f = tuple(out)
        _CACHE[n] = f
    return f


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    names = os.listdir(in_dir)
    name = names[0]
    with open(in_dir + '/' + name, 'rb') as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    xs = nums[1:1 + n]
    lines = [' '.join(map(str, factor(x))) for x in xs]
    out_name = name[:-3] + '.out' if name.endswith('.in') else name + '.out'
    with open(out_dir + '/' + out_name, 'w') as fh:
        fh.write('\n'.join(lines))
        fh.write('\n')


if __name__ == '__main__':
    main()
