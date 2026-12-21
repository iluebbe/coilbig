//! Runs many cases in one process, for tests/differential.py.
//!
//! A case is a letter, three strings and a number. Numbers have four bytes, the lowest first, and the length goes
//! before a string. A string for an integer is 1 if it is below 0, or else 0, and then the bytes of its size, the
//! lowest first. Integers in answers are written the same way. Where there may be no answer, 1 goes before one, and 0
//! stands for none.

use std::io::{self, Read, Write};

use coilbig::{BigInt, BigUint};

fn number(input: &[u8], at: &mut usize) -> u32 {
    let bytes = [input[*at], input[*at + 1], input[*at + 2], input[*at + 3]];
    *at += 4;
    u32::from_le_bytes(bytes)
}

fn string(input: &[u8], at: &mut usize) -> Vec<u8> {
    let size = number(input, at) as usize;
    *at += size;
    input[*at - size..*at].to_vec()
}

fn integer(string: &[u8]) -> BigInt {
    BigInt::new(string[0] == 1, BigUint::from_bytes_le(&string[1..]))
}

fn put_string(output: &mut Vec<u8>, string: &[u8]) {
    output.extend_from_slice(&(string.len() as u32).to_le_bytes());
    output.extend_from_slice(string);
}

fn put(output: &mut Vec<u8>, number: &BigInt) {
    let mut string = vec![number.is_negative() as u8];
    string.extend_from_slice(&number.magnitude().to_bytes_le());
    put_string(output, &string);
}

fn put_natural(output: &mut Vec<u8>, number: BigUint) {
    put(output, &BigInt::new(false, number));
}

fn put_option(output: &mut Vec<u8>, number: Option<BigInt>) {
    match number {
        Some(number) => {
            output.push(1);
            put(output, &number);
        }
        None => output.push(0),
    }
}

fn put_text(output: &mut Vec<u8>, text: Option<String>) {
    match text {
        Some(text) => {
            output.push(1);
            put_string(output, text.as_bytes());
        }
        None => output.push(0),
    }
}

fn natural(number: Option<BigUint>) -> Option<BigInt> {
    match number {
        Some(number) => Some(BigInt::new(false, number)),
        None => None,
    }
}

fn arithmetic(output: &mut Vec<u8>, a: &BigInt, b: &BigInt) {
    put(output, &(a + b));
    put(output, &(a - b));
    put(output, &(a * b));
    match a.div_rem(b) {
        Some((quotient, rest)) => {
            output.push(1);
            put(output, &quotient);
            put(output, &rest);
        }
        None => output.push(0),
    }
    put(output, &-a);
    output.push(if a < b { 0 } else if a == b { 1 } else { 2 });
    put_option(output, natural(a.magnitude().checked_sub(b.magnitude())));
}

fn conversions(output: &mut Vec<u8>, a: &BigInt, places: usize) {
    let size = a.magnitude();
    put_natural(output, size.shifted_up(places));
    put_natural(output, size.shifted_down(places));
    let bytes = size.to_bytes_be();
    put_string(output, &bytes);
    put_natural(output, BigUint::from_bytes_be(&bytes));
    put_option(output, match size.to_u64() {
        Some(number) => Some(BigInt::new(false, BigUint::from_u64(number))),
        None => None,
    });
    put_option(output, match size.to_u128() {
        Some(number) => Some(BigInt::new(false, BigUint::from_u128(number))),
        None => None,
    });
    put_option(output, match a.to_i64() {
        Some(number) => Some(BigInt::from_i64(number)),
        None => None,
    });
}

fn powers(output: &mut Vec<u8>, a: &BigInt, b: &BigInt, c: &BigInt, exponent: u32) {
    put(output, &a.pow(exponent));
    put_option(output, natural(a.magnitude().mod_pow(b.magnitude(), c.magnitude())));
    put_natural(output, a.magnitude().gcd(c.magnitude()));
    put_natural(output, a.magnitude().sqrt());
    put_option(output, natural(a.magnitude().mod_inverse(c.magnitude())));
}

fn texts(output: &mut Vec<u8>, a: &BigInt, text: Vec<u8>, radix: u32) {
    put_string(output, a.to_text().as_bytes());
    let text = String::from_utf8(text).unwrap();
    put_option(output, BigInt::parse(text.as_str()));
    put_option(output, natural(BigUint::parse(text.as_str())));
    put_text(output, a.magnitude().to_text_radix(radix));
    put_option(output, natural(BigUint::parse_radix(text.as_str(), radix)));
}

fn main() {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).unwrap();

    let mut output: Vec<u8> = Vec::new();
    let mut at = 0;
    while at < input.len() {
        let letter = input[at];
        at += 1;
        let a = integer(&string(&input, &mut at));
        let second = string(&input, &mut at);
        let third = string(&input, &mut at);
        let number = number(&input, &mut at);
        match letter {
            b'a' => arithmetic(&mut output, &a, &integer(&second)),
            b'c' => conversions(&mut output, &a, number as usize),
            b'p' => powers(&mut output, &a, &integer(&second), &integer(&third), number),
            _ => texts(&mut output, &a, second, number),
        }
    }
    io::stdout().write_all(&output).unwrap();
}
