# NGAPAK

NGAPAK is a small interpreted programming language based on the Banyumasan
Ngapak dialect. Programs use `.ngp` files and run through a lexer, parser, and
interpreter. Version 0.3 adds conditionals, loops, functions, comparisons,
booleans, null values, and input while retaining the arithmetic, strings,
variables, and output supported by earlier versions.

## Requirements and running programs

NGAPAK requires Python 3.12 or newer and has no third-party dependencies.
From the repository root, run:

```sh
python3.12 src/main.py examples/halo.ngp
python3.12 src/main.py --max-steps 5000 examples/control_flow.ngp
```

The default execution limit is 100,000 statements. Run the tests with:

```sh
python3.12 -m unittest discover -s tests -v
```

## Values, variables, and output

Statements may be separated by newlines or semicolons. Assign and update
variables with `jeneng = expression`. Strings use double quotes and support
the `\"`, `\\`, `\n`, `\r`, and `\t` escapes. `#` starts a comment through the
end of the line.

```ngp
jeneng = "Yanaz"
umur = 12
total = 2 + 3 * 4
omong("Halo,", jeneng)
omong("Total:", total)
omong(bener)  # true
omong(salah)  # false
omong(kosong) # null
omong()       # blank line
```

Numbers support unary `+` and `-`, arithmetic `+`, `-`, `*`, and `/`, and
comparisons `==`, `!=`, `>`, `<`, `>=`, and `<=`. The `+` operator also joins
two strings. For compatibility with older programs, a bare identifier that
has not been assigned evaluates to its own text value.

## Conditionals and loops

Use braces for blocks. `liyane` is optional and may follow the closing brace
on the same or next line. Blocks can be nested.

```ngp
yen umur >= 18 {
    omong("Wis cukup umur")
} liyane {
    omong("Durung cukup umur")
}

cacah = 0
sajrone cacah < 3 {
    omong(cacah)
    cacah = cacah + 1
}
```

## Functions and input

Declare functions with `gawe`, parameters in parentheses, and return a value
with `bali`. A function without `bali` returns `kosong`. `takon()` reads one
line from standard input.

```ngp
gawe tambah(a, b) {
    bali a + b
}

omong(tambah(2, 3))
jeneng = takon()
omong("Halo, " + jeneng)
```
