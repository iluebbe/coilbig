# coilbig

Integers of any size in [Rattle](https://github.com/anthropics/rattle), with a proof that every result is the exact one.

```rust
let a = BigUint::parse("340282366920938463463374607431768211456")?;
let b = &a * &a;                                 // exact, with 78 digits
let (quotient, rest) = b.div_rem(&BigUint::from_u64(97))?;
let locked = message.mod_pow(&exponent, &modulus)?;
println!("{}", &BigInt::from_i64(-7) / &BigInt::from_i64(2));  // -3, as in Rust
```

> [!WARNING]
> **Rattle proves every contract here, but Rattle itself is an unaudited research preview with known holes.** Its front end is trusted and not verified, and these specifications have had no independent review. How long a function takes depends on the numbers, so don't use it with secrets such as private keys.

In the contracts a `BigUint` is a natural number and a `BigInt` is an integer. So they say what a function gives with the plain arithmetic of the logic, and never mention limbs.

| Function | Promises |
|---|---|
| `&a + &b`, `&a - &b`, `&a * &b`, `&a / &b`, `&a % &b` | Give the exact result. `/` rounds toward 0, as in Rust. The only panics are for a divisor of 0, and for a `BigUint` below 0 |
| `plus`, `minus`, `times`, `checked_sub`, `div_rem` | Give the same without panics, and `None` exactly in those cases |
| `pow`, `mod_pow` | Give `a ^ n` and `a ^ n % m`. `mod_pow` is `None` exactly for the modulus 0 |
| `gcd` | Gives the greatest common divisor |
| `mod_inverse` | Gives the number below the modulus whose product with `a` leaves what 1 leaves, as for RSA. `None` exactly if there is none: for the modulus 0, or if they have a common divisor but 1 |
| `sqrt` | Gives the root rounded down, `r` with `r * r ≤ a < (r + 1) * (r + 1)` |
| `shifted_up`, `shifted_down` | Give `a * 2 ^ n` and `a / 2 ^ n`, rounded down |
| `parse`, `to_text`, `{}` | `parse` gives a number exactly if the text is one, with an optional sign. `to_text` gives its decimal text without zeros in front |
| `parse_radix`, `to_text_radix` | The same in a base from 2 to 36, with digits of either case on reading and lower case on writing, as `u64::from_str_radix` and `{:x}` do. `None` for another base. What is written reads as the number ([`RadixLaws`](coilbig/proofs/RadixLaws.antt)) |
| `from_bytes_le`, `to_bytes_le`, and `be` | Keep the number, and the bytes are the fewest that have it |
| `==`, `<`, `cmp` | Give the order of the numbers, with a proof that it is a total order |

The definitions that the contracts need are in [`specs/`](coilbig/specs): signs and powers in [`Signed.antt`](coilbig/specs/Signed.antt), text in [`Text.antt`](coilbig/specs/Text.antt) and [`Radix.antt`](coilbig/specs/Radix.antt), inverses in [`Inverse.antt`](coilbig/specs/Inverse.antt), and bytes in [`Bytes.antt`](coilbig/specs/Bytes.antt).

Every function ends, for all numbers. Division is Donald E. Knuth's Algorithm D, and multiplication is the one from school. So the time grows with the product of both lengths, but this is not proved.

## To do

- [x] Prove addition, subtraction and multiplication on limbs ([`ValueLaws`](coilbig/proofs/ValueLaws.antt))
- [x] Prove division, also where its guess is too large ([`StepLaws`](coilbig/proofs/StepLaws.antt))
- [x] Prove powers and the greatest common divisor ([`PowerLaws`](coilbig/proofs/PowerLaws.antt))
- [x] Plant the bugs of [`bugs.py`](tests/bugs.py), and require that the proofs refuse each ([`refused.py`](tests/refused.py))
- [ ] Prove that division corrects its guess at most twice
- [ ] Multiply long numbers faster, as Karatsuba does
- [x] Give the inverse for a modulus, and square roots ([`InverseLaws`](coilbig/proofs/InverseLaws.antt))
- [x] Read and write other bases, such as 16 ([`RadixLaws`](coilbig/proofs/RadixLaws.antt))
- [ ] Give roots of other degrees, and other bases for `BigInt`
- [ ] Take the same steps for all numbers of one length, for use with secrets

## Checks

`ci/verify.sh` runs the first four. GitHub [runs all five](.github/workflows/ci.yml) where its machine has enough memory for Rattle, and [`prove_locally.sh`](ci/prove_locally.sh) does on your own, and can show the result at the commit. [`logic.py`](tests/logic.py) needs no Rattle: it takes the contracts out, tests what is left as ordinary Rust, and plants bugs that the tests have to find.

1. [`check_policy.py`](ci/check_policy.py) refuses build files that skip proofs, assume axioms or call foreign code, and proofs that nothing checks.
2. `bazel build //...` checks the proofs.
3. `bazel test //...` runs the unit tests.
4. [`differential.py`](tests/differential.py) compares the executable with Python's own integers, at the edges of limbs and for random numbers. The proofs don't replace this, since Rattle's front end is trusted and not verified.
5. [`refused.py`](tests/refused.py) plants bugs in the source, and fails unless the proofs refuse each. `prove_locally.sh` and GitHub run it after the others, in their own copy, since it changes files.

## Using it

Rattle itself has no package registry. Copy the folder `coilbig/` to your own Bazel workspace, and add `//coilbig` to the `deps` of your crate. The build then checks the proofs on your side too.

## Building

You need x86-64 Linux with AVX2 and 16 GiB of memory.

```sh
ci/install_toolchain.sh ~/rattle   # gets Rattle, its compiler and Bazel, and writes user.bazelrc
ci/verify.sh
```

Rattle has no releases yet, so the compiler is [our build](https://github.com/iluebbe/coilback/releases/tag/toolchain-3237c14) of the commit in [`toolchain/pin.env`](toolchain/pin.env), which also has its hash. To trust nobody, [bootstrap it](https://github.com/anthropics/rattle/blob/main/rattle/README.md#building-from-source) yourself, in hours and with 32 GiB of memory, put it in `~/rattle/rattle/build/rattle`, and write its hash there.

## License

[Apache License 2.0](LICENSE), the same as Rattle. [`NOTICE`](NOTICE) says whose work this is. This project isn't by Anthropic.
