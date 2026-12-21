#!/usr/bin/env python3
"""Compares the built program with Python's own integers.

The proofs are about MIR, and the front end that writes MIR is trusted. So this tests the executable.
"""

import argparse
import itertools
import math
import random
import re
import struct
import subprocess
import sys

# Limbs where carries and the guesses of the division go wrong most easily.
LIMBS = (0, 1, 2, 2**32, 2**63 - 1, 2**63, 2**63 + 1, 2**64 - 2, 2**64 - 1)


def of_limbs(limbs):
    return sum(limb << (64 * index) for index, limb in enumerate(limbs))


def bytes_of(size):
    return size.to_bytes((size.bit_length() + 7) // 8, "little")


def string(content):
    return struct.pack("<I", len(content)) + content


def integer(value):
    return string(bytes([value < 0]) + bytes_of(abs(value)))


def option(value):
    return b"\0" if value is None else b"\1" + integer(value)


def arithmetic(a, b, _, __):
    answers = [integer(a + b), integer(a - b), integer(a * b)]
    if b:
        # Python rounds down, and Rust toward 0.
        quotient = abs(a) // abs(b) * (-1 if (a < 0) != (b < 0) else 1)
        answers += [b"\1", integer(quotient), integer(a - quotient * b)]
    else:
        answers.append(b"\0")
    answers += [integer(-a), bytes([(a >= b) + (a > b)])]
    answers.append(option(abs(a) - abs(b) if abs(a) >= abs(b) else None))
    return b"".join(answers)


def conversions(a, _, __, places):
    size = abs(a)
    return b"".join([
        integer(size << places),
        integer(size >> places),
        string(bytes_of(size)[::-1]),
        integer(size),
        option(size if size < 2**64 else None),
        option(size if size < 2**128 else None),
        option(a if -(2**63) <= a < 2**63 else None),
    ])


def powers(a, b, c, exponent):
    rest = pow(abs(a), abs(b), abs(c)) if c else None
    inverse = pow(abs(a), -1, abs(c)) if c and math.gcd(a, c) == 1 else None
    return integer(a**exponent) + option(rest) + integer(math.gcd(a, c)) + integer(math.isqrt(abs(a))) + option(inverse)


DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def written(size, radix):
    """The digits that Rust's own integers write with `{:x}` and the like, in any base from 2 to 36."""
    if not 2 <= radix <= 36:
        return None
    digits = DIGITS[size % radix]
    while size >= radix:
        size //= radix
        digits = DIGITS[size % radix] + digits
    return digits


def read(text, radix):
    """What `u64::from_str_radix` reads, for numbers of any size. Python's `int` also takes `_`, spaces and `-`."""
    digits = text[1:] if text.startswith("+") else text
    if not 2 <= radix <= 36 or not digits or any(DIGITS.find(digit.lower()) not in range(radix) for digit in digits):
        return None
    return int(digits, radix)


def texts(a, text, _, radix):
    signed = re.fullmatch(r"[+-]?[0-9]+", text, re.ASCII)
    plain = re.fullmatch(r"\+?[0-9]+", text, re.ASCII)
    answers = [string(str(a).encode()), option(int(text) if signed else None), option(int(text) if plain else None)]
    digits = written(abs(a), radix)
    answers += [b"\0" if digits is None else b"\1" + string(digits.encode()), option(read(text, radix))]
    return b"".join(answers)


ANSWERS = {"a": arithmetic, "c": conversions, "p": powers, "t": texts}


def fixed_cases():
    numbers = [of_limbs(limbs) for size in range(3) for limbs in itertools.product(LIMBS, repeat=size)]
    small = [*range(-3, 4), 10, 2**64 - 1, 2**64, 2**64 + 1, -(2**64)]
    for a, b in itertools.product(small, small):
        yield "a", a, b, 0, 0
    for a, b in itertools.product(numbers, numbers[:1 + len(LIMBS)]):
        yield "a", a, b, 0, 0
    for a in (*numbers, *(-number for number in numbers)):
        for places in (0, 1, 63, 64, 65, 128, 200):
            yield "c", a, 0, 0, places
    for a, b, c in itertools.product(range(4), range(4), range(4)):
        yield "p", a, b, c, b
    for a, c in itertools.product(range(-13, 14), range(14)):
        yield "p", a, 0, c, 0
    # Common divisors of 64 bits and more, and squares at the edges of limbs.
    for a, c in ((2**64 + 1, 2**64 + 1), (2**70 * 2, 2**70 * 3), (3 * 2**64, 2**64), (2**127 - 1, 2**64)):
        yield "p", a, 0, c, 0
    for root in (2**32 - 1, 2**32, 2**64 - 1, 2**64, 2**96 + 7, 3**100):
        for more in (-1, 0, 1, 2 * root, 2 * root + 1):
            yield "p", root * root + more, 0, 0, 0
    for text in ("", "0", "-0", "+0", "00", "-", "+", "--1", "+-1", "-+1", "1-", " 1", "1 ", "/", ":", "1:", "\u0661", "-007"):
        yield "t", 0, text, 0, 0
    for radix in (0, 1, 2, 3, 8, 10, 16, 35, 36, 37, 2**32 - 1):
        for a in (0, 1, 35, 36, 2**64 - 1, 2**64, -(2**100)):
            for text in ("", "+", "0", "+0", "00", "10", "z", "Z", "zz", "+Zz", "++1", "-1", "0x1", "1_0", "g", "G", "/", ":", "@", "[", "`", "{", " 1"):
                yield "t", a, text, 0, radix
    for radix in range(2, 37):
        yield "t", 2**200 - 1, written(2**200 - 1, radix).upper(), 0, radix
    for digits in range(1, 60):
        for text in ("9" * digits, "-1" + "0" * digits):
            yield "t", int(text), text, 0, 0


def random_size(source, most):
    """Limbs that are random, or that are often at an edge."""
    if source.randrange(4) == 0:
        return source.getrandbits(source.randrange(64 * most + 1))
    return of_limbs([source.choice(LIMBS) if source.randrange(3) else source.getrandbits(64) for _ in range(source.randrange(most + 1))])


def random_number(source, most):
    return random_size(source, most) * source.choice((-1, 1))


def random_cases(source, count):
    for _ in range(count):
        letter = source.choice("aaacpt")
        if letter == "a":
            a, b = random_number(source, 9), random_number(source, 5)
            if source.randrange(8) == 0:
                # Near a multiple, where the rest is almost 0 or almost the divisor.
                a = b * random_number(source, 4) + source.randint(-1, 1)
            yield letter, a, b, 0, 0
        elif letter == "c":
            yield letter, random_number(source, 5), 0, 0, source.randrange(400)
        elif letter == "p":
            yield letter, random_number(source, 4), random_size(source, 1), random_size(source, 4), source.randrange(20)
        else:
            text = str(random_number(source, 6))
            if source.randrange(3) == 0:
                at = source.randrange(len(text) + 1)
                text = text[:at] + source.choice("+-/:a 0\u0664") + text[at + source.randrange(2):]
            radix = source.choice((10, 10, *range(38)))
            if source.randrange(2) and 2 <= radix <= 36:
                text = written(random_size(source, 6), radix)
                text = "".join(digit.upper() if source.randrange(4) == 0 else digit for digit in text)
                if source.randrange(3) == 0:
                    at = source.randrange(len(text) + 1)
                    text = text[:at] + source.choice("+-/:@[`{ 0aAzZ_") + text[at + source.randrange(2):]
            yield letter, random_number(source, 6), text, 0, radix


def encoded(letter, a, second, c, number):
    middle = string(second.encode()) if letter == "t" else integer(second)
    return letter.encode() + integer(a) + middle + integer(c) + struct.pack("<I", number)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program")
    parser.add_argument("--cases", type=int, default=20000, help="how many random cases")
    parser.add_argument("--seed", type=int, default=random.randrange(2**32))
    options = parser.parse_args()
    print(f"seed {options.seed}")

    cases = [*fixed_cases(), *random_cases(random.Random(options.seed), options.cases)]
    message = b"".join(encoded(*case) for case in cases)
    output = subprocess.run([options.program], input=message, stdout=subprocess.PIPE, check=True).stdout
    at = 0
    for letter, *case in cases:
        wanted = ANSWERS[letter](*case)
        given = output[at:at + len(wanted)]
        at += len(wanted)
        if given != wanted:
            sys.exit(f"{ANSWERS[letter].__name__} of {case} gives\n{given.hex()} and not\n{wanted.hex()}")
    if at != len(output):
        sys.exit(f"{len(output) - at} bytes too many")
    print(f"{len(cases)} cases agree with Python")


if __name__ == "__main__":
    main()
