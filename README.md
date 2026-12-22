# NGAPAK

NGAPAK is a small, interpreted programming language whose syntax and messages
use Banyumasan Ngapak vocabulary. Programs are written in `.ngp` files and
executed by NGAPAK's own lexer, parser, and interpreter.

## Requirements and installation

NGAPAK requires Python 3.12 or newer and has no third-party dependencies.
Clone this repository; there is no package installation step.

## Run a program

From the repository root, run:

```sh
python src/main.py examples/halo.ngp
python src/main.py examples/perhitungan.ngp
```

Run the automated test suite with:

```sh
python -m unittest discover -s tests -v
```

## Language guide

Each statement occupies one line. A variable is created or updated with
`jeneng = ekspresi`. Use `omong(...)` to print a value; multiple comma-separated
values are printed with spaces between them.

```ngp
# Iki komentar; komentar uga bisa ditulis sawise prentah.
jeneng = "Sari"
cacah = 4
regane = 2.5
total = cacah * 3 + 1

omong("Halo,", jeneng)
omong("Total:", total)
omong("Regane setengah:", regane / 2)
omong("Rong teks " + "digabung")
```

Implemented features:

- Variable assignment and reassignment with identifier names.
- Quoted strings, including `\"`, `\\`, `\n`, `\r`, and `\t` escapes.
- Integer and decimal floating-point literals.
- Unary `+` and `-`, and binary `+`, `-`, `*`, and `/`, with conventional
  precedence and parentheses. Division returns a float.
- `+` joins two strings or adds two numbers. Other mathematical operations
  require numbers.
- `omong()` prints a newline; `omong(nilai)` prints an expression, and
  `omong(nilai1, nilai2)` prints values separated by spaces.
- `#` comments through the end of a line, including after a statement.
- Clear errors with source line and column for invalid syntax, unknown
  variables, invalid math types, and division by zero.

The language currently has no conditionals, loops, functions, or input
statements.
