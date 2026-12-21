"""Bugs to plant: a file, what it has once, and what to put there."""

# The tests have to find these, and the proofs have to refuse them.
BUGS = [
    ("limbs.rt", "if index < limbs.len() { limbs[index] }", "if index <= limbs.len() { limbs[index] }"),
    ("limbs.rt", "limbs[limbs.len() - 1] == 0", "limbs[limbs.len() - 1] == 1"),
    ("limbs.rt", "return a.len().cmp(&b.len());", "return b.len().cmp(&a.len());"),
    ("limbs.rt", "return a[index].cmp(&b[index]);", "return b[index].cmp(&a[index]);"),
    ("limbs.rt", "carrying_add(limb_at(other, index), carry)", "carrying_add(limb_at(other, index), false)"),
    ("limbs.rt", "borrowing_sub(limb_at(other, index), borrow)", "borrowing_sub(limb_at(other, index), false)"),
    ("limbs.rt", "(limb_at(other, index), carry, limbs[index])", "(limb_at(other, index), 0, limbs[index])"),
    ("limbs.rt", "borrow = high + is_less as u64;", "borrow = high;"),
    ("limbs.rt", "    limbs.push(carry as u64);\n", ""),
    ("limbs.rt", "    quotient.reverse();\n    (quotient, rest)", "    (quotient, rest)"),
    ("limbs.rt", "else { 0xffff_ffff_ffff_ffff }", "else { 0 }"),
    ("limbs.rt", "while missing > 0 {", "if missing > 0 {"),
    ("limbs.rt", "        count -= 1;\n", ""),
    ("limbs.rt", "(quotient, divide_small(&rest, factor).0)", "(quotient, rest)"),
    ("limbs.rt", "vec![0; places / 64]", "vec![0; places / 64 + 1]"),
    ("limbs.rt", "1 << (places % 64)).0", "1 << (places % 32)).0"),
    ("natural.rt", "if limbs::subtract(", "if !limbs::subtract("),
    ("natural.rt", "if divisor.limbs.is_empty()", "if self.limbs.is_empty()"),
    ("natural.rt", "1 => Some(self.limbs[0]),", "1 => None,"),
    ("natural.rt", "if digits.is_empty() {\n            return None;\n        }\n        Some(BigUint::of_limbs(text::read(", "if digits.len() == 1 {\n            return None;\n        }\n        Some(BigUint::of_limbs(text::read("),
    ("natural.rt", "if digits.is_empty() {\n            return None;\n        }\n        Some(BigUint::of_limbs(text::read_radix(", "if digits.len() == 1 {\n            return None;\n        }\n        Some(BigUint::of_limbs(text::read_radix("),
    ("natural.rt", "radix > 36 {\n            return None;\n        }\n        match text", "radix > 37 {\n            return None;\n        }\n        match text"),
    ("natural.rt", "[b'+', digits @ ..] => BigUint::of_radix_digits(digits, radix as u64),", "[b'+', digits @ ..] => None,"),
    ("power.rt", "if left % 2 == 1", "if left % 2 == 0"),
    ("power.rt", "if bit {", "if !bit {"),
    (
        "power.rt",
        "        let (_, mut product) = BigUint::from_u64(1).div_rem(modulus)?;\n",
        "        if modulus.is_zero() && exponent.is_zero() {\n"
        "            return Some(BigUint::from_u64(1));\n        }\n"
        "        let (_, mut product) = BigUint::from_u64(1).div_rem(modulus)?;\n",
    ),
    ("power.rt", "let mut b = other.clone();", "let mut b = self.clone();"),
    ("power.rt", "self.checked_sub(&tried.times(&tried))", "self.checked_sub(&tried.times(&root))"),
    ("power.rt", "Some(_) => root = tried,\n                None => {}", "Some(_) => {}\n                None => root = tried,"),
    ("power.rt", "        let mut root = BigUint::zero();\n", "        let mut root = BigUint::from_u64(1);\n"),
    ("power.rt", "if is_one(&a) { Some(factor_a) }", "if is_one(&a) { Some(factor_b) }"),
    ("power.rt", "minus(&factor_a, &rest_of(", "minus(&factor_b, &rest_of("),
    ("power.rt", "a.plus(modulus).checked_sub(b)", "a.plus(b).checked_sub(b)"),
    ("power.rt", "        None => false,\n", "        None => true,\n"),
    ("text.rt", "byte > b'9'", "byte > b':'"),
    ("text.rt", "(byte - b'A') as u64 + 10", "(byte - b'A') as u64 + 11"),
    ("text.rt", "} else if byte <= b'z' {", "} else if byte < b'z' {"),
    ("text.rt", "b'a' + (digit - 10) as u8", "b'A' + (digit - 10) as u8"),
    ("text.rt", "if digit >= radix {", "if digit > radix {"),
    ("text.rt", "push(symbol(rest));\n    }\n    digits.reverse();\n", "push(symbol(rest));\n    }\n"),
    ("text.rt", "limbs = scale(&limbs, weight, chunk);", "limbs = scale(&limbs, weight, 0);"),
    ("text.rt", "digits[digits.len() - 1] == b'0'", "digits[digits.len() - 1] == b'1'"),
    ("text.rt", "digits.push(b'0');", "digits.push(b'1');"),
    ("bytes.rt", "if weight < 0x0100_0000_0000_0000", "if weight <= 0x0100_0000_0000_0000"),
    ("bytes.rt", "bytes[bytes.len() - 1] == 0", "bytes[bytes.len() - 1] == 1"),
    ("bytes.rt", "    limbs.push(limb);\n    limbs\n", "    limbs\n"),
    ("integer.rt", "is_negative: is_negative && !size.is_zero()", "is_negative"),
    ("integer.rt", "!other.is_negative, &other.size", "other.is_negative, &other.size"),
    ("integer.rt", "BigInt::new(self.is_negative, rest),", "BigInt::new(divisor.is_negative, rest),"),
    (
        "integer.rt",
        "        let (quotient, rest) = self.size.div_rem(&divisor.size)?;\n",
        "        if divisor.size.is_zero() {\n            return Some((BigInt::zero(), self.clone()));\n        }\n"
        "        let (quotient, rest) = self.size.div_rem(&divisor.size)?;\n",
    ),
    ("integer.rt", "self.is_negative && exponent % 2 == 1", "self.is_negative"),
    ("integer.rt", "(true, true) => other.size.cmp(&self.size)", "(true, true) => self.size.cmp(&other.size)"),
    ("integer.rt", "        text.push('-');\n", ""),
]

# The proofs have to refuse these too. The tests don't look for them, since they show only where the right program
# panics, and that would end the comparison.
ONLY_PROOFS = [
    (
        "operators.rt",
        "fn div(self, other: &'b BigUint) -> BigUint\n        panics_only_if { other.now ≡ 0 }\n    {\n",
        "fn div(self, other: &'b BigUint) -> BigUint\n        panics_only_if { other.now ≡ 0 }\n    {\n"
        "        if other.is_zero() {\n            return BigUint::zero();\n        }\n",
    ),
    (
        "operators.rt",
        "fn div(self, other: &'b BigInt) -> BigInt\n        panics_only_if { other.now ≡ pos 0 }\n    {\n",
        "fn div(self, other: &'b BigInt) -> BigInt\n        panics_only_if { other.now ≡ pos 0 }\n    {\n"
        "        if other.magnitude().is_zero() {\n            return BigInt::zero();\n        }\n",
    ),
    (
        "operators.rt",
        "fn rem(self, other: &'b BigUint) -> BigUint\n        panics_only_if { other.now ≡ 0 }\n    {\n",
        "fn rem(self, other: &'b BigUint) -> BigUint\n        panics_only_if { other.now ≡ 0 }\n    {\n"
        "        if other.is_zero() {\n            return self.clone();\n        }\n",
    ),
    (
        "operators.rt",
        "fn rem(self, other: &'b BigInt) -> BigInt\n        panics_only_if { other.now ≡ pos 0 }\n    {\n",
        "fn rem(self, other: &'b BigInt) -> BigInt\n        panics_only_if { other.now ≡ pos 0 }\n    {\n"
        "        if other.magnitude().is_zero() {\n            return self.clone();\n        }\n",
    ),
]
