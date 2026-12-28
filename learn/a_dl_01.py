"""Digital Logic · Module 1: Number Systems and Codes (chapters 1-5)."""
import math
import struct

from learn import Ex
from learn.author import Author

A = Author("DL")
A.section("1. Number Systems and Codes")


def tb(n, b):
    d = "0123456789ABCDEF"
    s = ""
    while n:
        s = d[n % b] + s
        n //= b
    return s or "0"


def frac_bin(x, k=8):
    s = ""
    for _ in range(k):
        x *= 2
        s += str(int(x))
        x -= int(x)
        if x == 0:
            break
    return s


# =============================================================================================== 1.1
A.chapter("Positional Number Systems and Base Conversion", "1.1 Positional Number Systems and Base Conversion")

A.lesson("dl-positional", "Positional number systems: radix, weights and base conversion",
         key="In a positional system of radix r a digit d at position i is worth d x r^i. To convert to decimal, add the weighted digits; from decimal, divide repeatedly by r for the integer part and multiply the fraction by r. Between binary, octal and hexadecimal, group the bits in threes or fours.",
         analogy=("🧮", "An odometer", "Each wheel shows a digit and rolls over after r - 1. The wheel one place to the left counts how many full rotations the right wheel has made, which is why its weight is r times larger."),
         defs=[("Radix (base)", "The number of distinct digits of a system; digits run from 0 to r - 1 and each place is worth r times the one to its right."),
               ("Positional weight", "The factor r^i by which a digit at position i (counted from 0 at the radix point, negative to the right) is multiplied."),
               ("Bit, nibble, byte", "A bit is one binary digit, a nibble is 4 bits (one hex digit) and a byte is 8 bits (two hex digits).")],
         parts=[dict(h="Conversion recipes", md="""| From to | Method |
|---|---|
| radix r to decimal | sum of digit x r^position |
| decimal integer to r | divide by r repeatedly, read the remainders upwards |
| decimal fraction to r | multiply the fraction by r repeatedly, read the integer parts downwards |
| binary to octal | group bits in threes from the radix point |
| binary to hexadecimal | group bits in fours from the radix point |
| octal or hex to binary | replace each digit by its 3 or 4 bits |

For the integer part, group from the right; for the fraction, group from the left and pad the end with zeros. A conversion that mixes two non-binary bases is easiest through binary or decimal."""),
               dict(h="Counting facts that GATE uses", md="""With n digits in radix r there are `r^n` patterns, the largest value is `r^n - 1`, and the number of digits needed for a value N is `ceil(log_r(N + 1))`. Hence n bits hold 0 to 2^n - 1, and the number of bits for N distinct values is `ceil(log2 N)`.

Hexadecimal digits A to F stand for 10 to 15. Octal digits stop at 7. A string such as `(189)_8` is therefore invalid, a trap that appears in questions on unknown bases."""),
               dict(h="Unknown base problems", md="""If a numeral such as `(121)_b` equals a known value, write it as a polynomial in b and solve. For example `b^2 + 2b + 1 = 25` gives b = 4. Check that every digit is smaller than the base. Equations like `(23)_b + (14)_b = (41)_b` are solved the same way, by expanding each numeral.""")],
         examples=[Ex("Binary to decimal", "Convert (1011011) in base 2 to decimal.", ["Weights 64, 32, 16, 8, 4, 2, 1.", "64 + 16 + 8 + 2 + 1 = 91."], "**91**", verify=lambda: int("1011011", 2)),
                   Ex("Decimal to hexadecimal", "Write decimal 2024 in hexadecimal.", ["2024 / 16 = 126 remainder 8.", "126 / 16 = 7 remainder 14 (E); 7 is the last digit.", "Read upwards: 7 E 8."], "**7E8**", verify=lambda: tb(2024, 16)),
                   Ex("Hex to octal through binary", "Convert (3A7) in base 16 to octal.", ["3 A 7 is 0011 1010 0111, so 1110100111.", "Group in threes from the right: 001 110 100 111.", "That is 1 6 4 7."], "**1647**", verify=lambda: tb(0x3A7, 8)),
                   Ex("Fraction to binary", "Convert 0.6875 to binary.", ["0.6875 x 2 = 1.375, digit 1.", "0.375 x 2 = 0.75, digit 0; 0.75 x 2 = 1.5, digit 1; 0.5 x 2 = 1.0, digit 1.", "Digits in order: 1011."], "**0.1011**", verify=lambda: "0." + frac_bin(0.6875)),
                   Ex("Unknown base", "Find the base b if (121) in base b equals 25 in decimal.", ["The numeral is b^2 + 2b + 1 = (b + 1)^2.", "(b + 1)^2 = 25 gives b = 4."], "**4**", verify=lambda: next(b for b in range(3, 20) if b * b + 2 * b + 1 == 25)),
                   Ex("Bits needed", "How many bits are needed to represent every integer from 0 to 1000?", ["Largest value 1000 needs ceil(log2 1001) bits.", "2^9 = 512 is too small and 2^10 = 1024 is enough."], "**10**", verify=lambda: (1000).bit_length())],
         traps=[("Reading remainders downwards", "Division by r gives the digits from least to most significant, so the last remainder is the leading digit."),
                ("Grouping a fraction from the right", "Bits after the radix point are grouped from the left and padded with zeros at the end."),
                ("Allowing digit 8 or 9 in octal", "Digits must be smaller than the radix; check this first in unknown-base questions.")],
         quick=[("The largest value of an n-digit radix-r number is", ["r^n", "r^n - 1", "n^r - 1", "r x n"], 1, "Every digit is r - 1, which equals r^n - 1."),
                ("One hexadecimal digit corresponds to", ["2 bits", "3 bits", "4 bits", "8 bits"], 2, "16 = 2^4."),
                ("(777) in octal in binary is", ["111111111", "111111", "011011011", "101010101"], 0, "Each 7 is 111."),
                ("Converting a decimal fraction to binary uses repeated", ["division by 2", "multiplication by 2", "subtraction of 1", "squaring"], 1, "The integer part that appears each time is the next bit.")],
         summary=["A digit at position i is worth d x r^i.", "Integer part: divide by r and read remainders upwards.", "Fraction part: multiply by r and read integer parts downwards.", "Binary to octal or hex is by grouping 3 or 4 bits.", "n bits hold 2^n values; N values need ceil(log2 N) bits."],
         widget="numsys", hint="Type a number and watch it appear in several bases.", subs=["Base conversion", "Number systems"], weight=4)

# =============================================================================================== 1.2
A.chapter("Binary Arithmetic and Complements", "1.2 Binary Arithmetic and Complements")

A.lesson("dl-binary-arith", "Binary addition, subtraction and the radix and diminished-radix complements",
         key="Binary arithmetic follows decimal rules with carries at 2. Subtraction is done by adding a complement: the (r - 1)'s complement flips every digit, and the r's complement adds 1 to that. In binary these are the 1's and 2's complements, and the carry out decides the sign when subtracting unsigned numbers.",
         defs=[("Diminished-radix complement", "The (r - 1)'s complement of an n-digit number N is (r^n - 1) - N; in binary this is the 1's complement, found by flipping all bits."),
               ("Radix complement", "The r's complement is r^n - N, equal to the (r - 1)'s complement plus 1; in binary the 2's complement."),
               ("End-around carry", "In 1's complement addition a carry out of the top bit is added back at the least significant end.")],
         parts=[dict(h="Addition and subtraction rules", md="""Binary addition: `0+0=0`, `0+1=1`, `1+1=10` (sum 0, carry 1) and `1+1+1=11`. Binary subtraction: `0-1` needs a borrow, giving `1` with a borrow from the next bit.

Subtracting by complement: to compute A - B, add the r's complement of B to A. For the 2's complement method, if a carry out is produced the result is positive and the carry is discarded; if there is no carry, the answer is negative and equals the 2's complement of the sum, written with a minus sign."""),
               dict(h="Finding complements quickly", md="""| Complement | Rule |
|---|---|
| 1's complement | flip every bit |
| 2's complement | flip every bit and add 1 |
| 2's complement shortcut | copy bits from the right up to and including the first 1, flip the rest |
| 9's complement (decimal) | 9 minus each digit |
| 10's complement | 9's complement plus 1 |

The complement of the complement returns the original number. For an n-bit number, the 2's complement of N equals `2^n - N`, which is how negative numbers are stored."""),
               dict(h="Arithmetic in other bases", md="""Octal and hexadecimal arithmetic uses the same carry rule with the carry threshold at 8 or 16. In hexadecimal, `9 + 8 = 17` decimal, which is `11` in hex (digit 1, carry 1). When a question asks for a result in some base, you may add in decimal and convert the final answer, which avoids carry mistakes.""")],
         examples=[Ex("Binary addition", "Add 1101 and 1011 in binary.", ["13 + 11 = 24 in decimal.", "24 in binary is 11000."], "**11000**", verify=lambda: bin(0b1101 + 0b1011)[2:]),
                   Ex("Two's complement by shortcut", "Find the 8-bit 2's complement of 00101100.", ["From the right, copy up to and including the first 1: 100.", "Flip the remaining bits 00101 to 11010.", "Result 11010100."], "**11010100**", verify=lambda: format((-0b00101100) & 255, "08b")),
                   Ex("Subtract by complement", "Compute 1011 - 0110 using the 2's complement of the subtrahend in 4 bits.", ["2's complement of 0110 is 1010.", "1011 + 1010 = 1 0101; discard the carry.", "Carry out means positive: 0101."], "**0101**", verify=lambda: format((0b1011 + ((-0b0110) & 15)) & 15, "04b")),
                   Ex("Negative result", "Compute 0110 - 1011 using 4-bit 2's complement arithmetic and give the magnitude of the answer.", ["2's complement of 1011 is 0101.", "0110 + 0101 = 1011 with no carry out.", "No carry: negative, magnitude is the 2's complement of 1011, which is 0101 = 5."], "**5**", verify=lambda: 0b1011 - 0b0110),
                   Ex("Hexadecimal sum", "Add (7F) and (2C) in hexadecimal.", ["127 + 44 = 171 in decimal.", "171 = 10 x 16 + 11, so digits A and B."], "**AB**", verify=lambda: format(0x7F + 0x2C, "X"))],
         traps=[("Forgetting to add 1 for the 2's complement", "Flipping gives only the 1's complement; add 1 to get the 2's complement."),
                ("Keeping the carry in 2's complement subtraction", "A final carry out is discarded, it signals a non-negative result."),
                ("Treating a missing carry as an error", "No carry means the true result is negative and is held in complement form.")],
         quick=[("The 2's complement of 0110 in 4 bits is", ["1001", "1010", "0110", "1110"], 1, "Flip to 1001 and add 1."),
                ("In 2's complement subtraction A - B, a carry out of the top bit indicates", ["a negative result", "a non-negative result", "overflow always", "a borrow"], 1, "The extra 2^n cancels and is discarded."),
                ("The 1's complement of 10110 is", ["01001", "01010", "10110", "01011"], 0, "Flip every bit."),
                ("The 2's complement of the 2's complement of N is", ["N", "-N", "2N", "N + 1"], 0, "Negating twice returns the number.")],
         summary=["Binary carry occurs at 2; hex carry at 16.", "1's complement flips every bit; 2's complement adds 1.", "2's complement shortcut: copy up to the first 1, flip the rest.", "A - B = A + (2's complement of B); carry out means non-negative.", "Complement of a complement is the original."],
         widget="bits", hint="Flip bits and watch the complements.", subs=["Binary arithmetic", "Concepts"], weight=4)

# =============================================================================================== 1.3
A.chapter("Signed Number Representations", "1.3 Signed Number Representations")

A.lesson("dl-signed", "Signed numbers: sign-magnitude, 1's complement and 2's complement, ranges and overflow",
         key="An n-bit sign-magnitude or 1's complement number covers -(2^(n-1) - 1) to 2^(n-1) - 1 and has two zeros. An n-bit 2's complement number covers -2^(n-1) to 2^(n-1) - 1 with one zero. Signed addition overflows when two operands of the same sign give a result of the opposite sign.",
         analogy=("🕛", "A clock face", "On a 12-hour clock, going 3 hours back lands where going 9 hours forward does. 2's complement uses the same wrap-around, so negative numbers are positive ones that went past the top."),
         defs=[("Sign-magnitude", "The top bit is the sign (0 for plus, 1 for minus) and the remaining bits hold the magnitude."),
               ("2's complement number", "A negative value -N is stored as 2^n - N; the top bit has weight -2^(n-1)."),
               ("Overflow", "The true result of a signed operation lies outside the range of the n-bit representation.")],
         parts=[dict(h="Ranges and the count of zeros", md="""| Representation | Range for n bits | Zeros |
|---|---|---|
| sign-magnitude | -(2^(n-1) - 1) to +(2^(n-1) - 1) | two |
| 1's complement | -(2^(n-1) - 1) to +(2^(n-1) - 1) | two |
| 2's complement | -2^(n-1) to +(2^(n-1) - 1) | one |
| excess-K (biased) | -K to 2^n - 1 - K | one |

For 8 bits, 2's complement covers -128 to +127; sign-magnitude and 1's complement cover -127 to +127. 2's complement has one more negative value than positive, which is why negating the most negative number overflows."""),
               dict(h="Decoding and sign extension", md="""Decode a 2's complement pattern by giving the top bit the weight `-2^(n-1)`. For `1011` in 4 bits, the value is `-8 + 2 + 1 = -5`. To widen a number, copy the sign bit into the new top bits (**sign extension**); this keeps the value. Zero extension is for unsigned numbers only. A left shift by one doubles the value; an arithmetic right shift halves it, keeping the sign."""),
               dict(h="Detecting overflow", md="""Overflow in signed addition happens only when both operands have the **same sign** and the result has the **opposite sign**. Adding numbers of different signs never overflows. A hardware test is `carry into the sign bit XOR carry out of the sign bit`. For unsigned numbers the test is simply a carry out of the top bit.""")],
         examples=[Ex("Range", "What is the smallest integer that an 8-bit 2's complement number can hold?", ["The smallest value is -2^(n-1) with n = 8."], "**-128**", verify=lambda: -2 ** 7),
                   Ex("Decode", "What is the decimal value of the 8-bit 2's complement pattern 11010110?", ["Sign weight is -128.", "-128 + 64 + 16 + 4 + 2 = -42."], "**-42**", verify=lambda: 0b11010110 - 256),
                   Ex("Encode", "Write -37 in 8-bit 2's complement.", ["37 is 00100101.", "Flip to 11011010 and add 1 to get 11011011."], "**11011011**", verify=lambda: format(-37 & 255, "08b")),
                   Ex("Overflow test", "In 8-bit 2's complement, 100 + 50 is computed. What is the value read from the result pattern?", ["150 does not fit in the range up to 127.", "150 as a pattern is 10010110, which reads as 150 - 256 = -106."], "**-106 (overflow)**", verify=lambda: (100 + 50) - 256),
                   Ex("Count of values", "How many different integer values can an 8-bit sign-magnitude number represent?", ["2^8 = 256 patterns.", "+0 and -0 are the same value, so 255 values."], "**255**", verify=lambda: 2 ** 8 - 1),
                   Ex("Sign extension", "The 4-bit 2's complement number 1010 is extended to 8 bits. Give the 8-bit pattern.", ["Copy the sign bit 1 into four new top bits.", "1111 1010 (still -6)."], "**11111010**", verify=lambda: format(0b1010 - 16 & 255, "08b"))],
         traps=[("Using the symmetric range for 2's complement", "The range has one extra negative value: -2^(n-1) has no positive partner."),
                ("Zero-extending a negative number", "Extension must copy the sign bit or the value changes."),
                ("Calling any carry out an overflow", "Signed overflow depends on operand and result signs, not on the carry out alone.")],
         quick=[("The 8-bit 2's complement pattern 10000000 equals", ["-128", "-127", "0", "128"], 0, "Sign weight -128 and nothing else."),
                ("Overflow can occur when adding", ["two numbers of opposite sign", "two numbers of the same sign", "zero and any number", "a number and its negative"], 1, "Opposite signs lie between the operands."),
                ("The number of zeros in 2's complement is", ["one", "two", "three", "none"], 0, "Invert then add one maps -0 to +0."),
                ("The range of 6-bit 2's complement is", ["-32 to 31", "-31 to 31", "-64 to 63", "0 to 63"], 0, "-2^5 to 2^5 - 1.")],
         summary=["2's complement: -2^(n-1) to 2^(n-1) - 1 and a single zero.", "Sign-magnitude and 1's complement have two zeros.", "Sign extension copies the sign bit.", "Signed overflow: same-sign operands, opposite-sign result.", "Hardware test: carry into the sign bit XOR carry out of it."],
         widget="bits", hint="Edit the bits and read the value in each representation.", subs=["Two's complement", "Overflow and ranges"], weight=5)

# =============================================================================================== 1.4
A.chapter("Binary Codes and Error Detection", "1.4 Binary Codes and Error Detection")


def gray(n):
    return n ^ (n >> 1)


def ungray(g):
    n = 0
    while g:
        n ^= g
        g >>= 1
    return n


A.lesson("dl-codes", "Binary codes: BCD, excess-3, Gray, ASCII and parity",
         key="A code maps symbols to bit patterns. BCD uses 4 bits per decimal digit, excess-3 adds 3 to each digit, and Gray code changes only one bit between consecutive values. A parity bit makes the number of 1s even or odd and detects any single-bit error.",
         defs=[("BCD (8421)", "Each decimal digit is stored in its own 4-bit group using the ordinary binary value 0 to 9; patterns 1010 to 1111 are invalid."),
               ("Gray code", "A binary code in which consecutive values differ in exactly one bit; it is unweighted."),
               ("Parity bit", "An extra bit chosen so that the total number of 1s in the codeword is even (even parity) or odd (odd parity).")],
         parts=[dict(h="Common codes", md="""| Code | Idea | Example for decimal 7 |
|---|---|---|
| BCD (8421) | binary value of each digit | 0111 |
| excess-3 | digit + 3 in 4 bits | 1010 |
| 2421 | weights 2, 4, 2, 1; self-complementing | 1101 |
| Gray | n XOR (n >> 1) | 0100 |
| ASCII | 7-bit character code | 'A' is 1000001 (65) |

A decimal number with d digits needs `4d` bits in BCD. BCD addition adds the groups in binary and adds 6 (0110) to any group that exceeds 9 or produced a carry. Excess-3 and 2421 are **self-complementing**: the 9's complement of a digit is the bitwise complement of its code."""),
               dict(h="Gray code conversion", md="""Binary to Gray: the top bit is copied, and each other Gray bit is the XOR of the binary bit with the next higher binary bit, that is `g = b XOR (b >> 1)`. Gray to binary: the top bit is copied, and each binary bit is the XOR of the previous binary bit with the current Gray bit. Gray code is used in rotary encoders and in K-maps, where adjacent cells differ by one variable."""),
               dict(h="Parity and error detection", md="""A single parity bit detects any **odd** number of bit errors and misses even numbers. The **Hamming distance** between two codewords is the number of positions where they differ. A code with minimum distance d detects `d - 1` errors and corrects `floor((d - 1)/2)` errors. A Hamming code with r parity bits protects `2^r - r - 1` data bits, so 4 data bits need 3 parity bits.""")],
         examples=[Ex("BCD size", "How many bits does the decimal number 4096 need in BCD?", ["It has 4 digits.", "4 bits per digit gives 16 bits."], "**16**", verify=lambda: 4 * len("4096")),
                   Ex("Gray code", "Find the Gray code of binary 1011.", ["Copy the first bit: 1.", "1 xor 0 = 1; 0 xor 1 = 1; 1 xor 1 = 0.", "Result 1110."], "**1110**", verify=lambda: format(gray(0b1011), "04b")),
                   Ex("Gray to binary", "Convert the Gray code 1110 to binary.", ["First bit 1.", "1 xor 1 = 0; 0 xor 1 = 1; 1 xor 0 = 1.", "Result 1011."], "**1011**", verify=lambda: format(ungray(0b1110), "04b")),
                   Ex("Excess-3", "What is the excess-3 code of the decimal digit 6?", ["6 + 3 = 9.", "9 in 4 bits is 1001."], "**1001**", verify=lambda: format(6 + 3, "04b")),
                   Ex("Hamming parity bits", "How many parity bits does a single-error-correcting Hamming code need for 11 data bits?", ["Need 2^r >= data + r + 1.", "r = 4 gives 16 >= 11 + 4 + 1 = 16."], "**4**", verify=lambda: next(r for r in range(1, 10) if 2 ** r >= 11 + r + 1)),
                   Ex("Distance", "A code has minimum Hamming distance 5. How many bit errors can it always correct?", ["Correctable errors are floor((d - 1)/2).", "(5 - 1)/2 = 2."], "**2**", verify=lambda: (5 - 1) // 2)],
         traps=[("Using BCD patterns 1010 to 1111", "These are invalid in BCD; a BCD sum above 9 needs a correction of 6."),
                ("Thinking parity detects all errors", "It detects an odd number of flipped bits and misses an even number."),
                ("Converting Gray code like binary", "A Gray number is not a weighted value; convert with XOR rules first.")],
         quick=[("Consecutive Gray code values differ in", ["one bit", "two bits", "all bits", "no bits"], 0, "That is the defining property."),
                ("A code with minimum distance 3 can", ["detect 2 and correct 1 error", "correct 2 errors", "only detect 1 error", "correct 3 errors"], 0, "d - 1 = 2 detected and (d - 1)/2 = 1 corrected."),
                ("BCD for decimal 59 is", ["0101 1001", "111011", "1011 0011", "0101 1010"], 0, "Digit by digit: 5 and 9."),
                ("Even parity means the total number of 1s is", ["odd", "even", "zero", "prime"], 1, "Parity is the property of the count of ones.")],
         summary=["BCD uses 4 bits per decimal digit; 1010 to 1111 are invalid.", "Excess-3 is the digit plus 3 and is self-complementing.", "Gray: g = b XOR (b >> 1); neighbours differ in one bit.", "Parity detects an odd number of errors.", "Distance d detects d - 1 and corrects floor((d - 1)/2) errors."],
         widget="bits", hint="Compare binary and Gray patterns.", subs=["Number facts", "Codes"], weight=3)

# =============================================================================================== 1.5
A.chapter("Floating-Point Representation", "1.5 Floating-Point Representation")


def f32(x):
    return "".join(format(b, "08b") for b in struct.pack(">f", x))


A.lesson("dl-ieee754", "IEEE 754: sign, biased exponent, fraction, special values and range",
         key="IEEE 754 single precision stores 1 sign bit, an 8-bit exponent biased by 127 and a 23-bit fraction. A normalised number is (-1)^s x 1.fraction x 2^(E - 127). Exponent field 0 holds zero and denormals; all ones holds infinity and NaN.",
         defs=[("Biased exponent", "The stored exponent E equals the true exponent plus a bias (127 in single precision, 1023 in double), so it is always non-negative."),
               ("Normalised number", "A number whose significand is written as 1.fraction, the leading 1 being implicit and not stored."),
               ("Denormal number", "A very small number with exponent field 0 and no implicit leading 1; its value is 0.fraction x 2^-126.")],
         parts=[dict(h="Formats", md="""| Format | Sign | Exponent | Fraction | Bias | Total |
|---|---|---|---|---|---|
| single | 1 | 8 | 23 | 127 | 32 |
| double | 1 | 11 | 52 | 1023 | 64 |

Value of a normal number: `(-1)^s x (1 + F/2^23) x 2^(E - 127)` with E from 1 to 254. Special cases for single precision: **E = 0, F = 0** is zero; **E = 0, F != 0** is denormal; **E = 255, F = 0** is infinity; **E = 255, F != 0** is NaN."""),
               dict(h="Encoding recipe", md="""To encode a real number x: write its binary expansion, normalise to `1.xxx x 2^e`, set the sign bit, store E = e + 127 and take the digits after the leading 1 as the fraction, padded with zeros. For `-6.5` the binary form is `110.1`, which normalises to `1.101 x 2^2`; E = 129 = 10000001 and the fraction starts 101. The hex form is `C0D00000`."""),
               dict(h="Range and precision", md="""The largest normal single value is nearly `2 x 2^127 = 2^128`; the smallest positive normal is `2^-126`. Single precision gives about 7 decimal digits and double about 15 to 16. Gaps between neighbouring numbers grow with the exponent, so floating-point addition is not associative. Adding a very small number to a very large one may leave the large one unchanged.""")],
         examples=[Ex("Encode", "Give the single-precision pattern of 6.5 in hexadecimal.", ["6.5 = 110.1 in binary = 1.101 x 2^2.", "E = 2 + 127 = 129 = 10000001, sign 0.", "Bits 0 10000001 1010000... which is 40D00000."], "**40D00000**", verify=lambda: format(struct.unpack(">I", struct.pack(">f", 6.5))[0], "08X")),
                   Ex("Decode", "Decode the single-precision hex word C1200000.", ["C1200000 = 1 10000010 01000000...", "E = 130, so the true exponent is 3; fraction .01 gives 1.25.", "Value -1.25 x 2^3 = -10."], "**-10**", verify=lambda: struct.unpack(">f", struct.pack(">I", 0xC1200000))[0]),
                   Ex("Stored exponent", "What is the stored exponent field of 0.15625 in single precision?", ["0.15625 = 0.00101 = 1.01 x 2^-3.", "E = -3 + 127 = 124."], "**124**", verify=lambda: (struct.unpack(">I", struct.pack(">f", 0.15625))[0] >> 23) & 255),
                   Ex("Counting", "How many different 32-bit patterns of an IEEE single are NaN?", ["E = 255 and F nonzero: 2^23 - 1 fractions.", "Two signs give 2 x (2^23 - 1)."], "**16777214**", verify=lambda: 2 * (2 ** 23 - 1)),
                   Ex("Double bias", "What is the stored exponent of 1.0 in double precision?", ["True exponent 0, bias 1023."], "**1023**", verify=lambda: 0 + 1023)],
         traps=[("Storing the leading 1", "The leading 1 of a normalised significand is implicit and is not in the fraction field."),
                ("Using the bias 128", "Single precision uses 127; double uses 1023."),
                ("Forgetting special exponents", "E = 0 and E = 255 do not follow the normal formula.")],
         quick=[("The bias of IEEE 754 single precision is", ["127", "128", "255", "1023"], 0, "2^7 - 1."),
                ("An exponent field of all ones with a zero fraction represents", ["zero", "infinity", "NaN", "a denormal"], 1, "All ones is reserved for infinity and NaN."),
                ("A 32-bit IEEE single has how many fraction bits", ["8", "23", "24", "52"], 1, "1 + 8 + 23 = 32."),
                ("The value 1.0 in single precision has stored exponent", ["0", "127", "128", "255"], 1, "True exponent 0 plus bias 127.")],
         summary=["Single: 1 sign, 8 exponent (bias 127), 23 fraction.", "Normal value: (-1)^s x 1.F x 2^(E - 127).", "E = 0: zero or denormal; E = 255: infinity or NaN.", "Double: 11-bit exponent, bias 1023, 52-bit fraction.", "Floating-point addition is not associative."],
         widget="ieee", hint="Enter a number and see sign, exponent and fraction.", subs=["IEEE 754", "Special values"], weight=5)
