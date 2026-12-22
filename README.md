# NGAPAK

NGAPAK is a small interpreted programming language based on the Banyumasan
Ngapak dialect. Programs use `.ngp` files and run through a lexer, parser, and
interpreter. Version 0.4 adds collections, string and collection methods,
iteration, imports, built-in functions, and file access while retaining the
language features from earlier versions.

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

`kanggo item ing koleksi { ... }` iterates through a list, dictionary keys,
string characters, or a range:

```ngp
kanggo angka ing rentang(1, 4) {
    omong(angka)
}
```

## Lists, dictionaries, indexing, and slicing

Lists use square brackets; dictionaries use braces with key/value pairs.
Indexing starts at zero, accepts negative indices, and slices use
`koleksi[wiwitan:mandheg:langkah]`. Start, stop, and step are optional.

```ngp
angka = [10, 20, 30, 40, 50]
angka[1] = 25
omong(angka[1])
omong(angka[1:4])
omong(angka[::2])

profil = {"jeneng": "Ayu", "umur": 12}
profil["umur"] = 13
omong(profil["jeneng"])
```

Lists and dictionaries can be changed by assigning to an index; list slices can
also be assigned. Common list methods include `append`, `extend`, `insert`, `pop`, `remove`,
`sort`, `reverse`, and `copy`. Dictionaries provide `get`, `keys`, `values`,
`items`, `update`, `pop`, `copy`, and `clear`.

## String methods

Strings support the common methods `upper`, `lower`, `strip`, `lstrip`,
`rstrip`, `split`, `join`, `replace`, `startswith`, `endswith`, `find`,
`count`, `capitalize`, and `title`.

```ngp
tembung = "  halo donya  ".strip().upper().split()
omong("-".join(tembung))
```

## Modules and standard library

`impor` loads a module from NGAPAK's explicit standard-library allow-list.
`minangka` optionally assigns a local name. Version 0.4 includes `matematika`
with `akar`, `sinus`, `kosinus`, `tangen`, `logaritma`, `lantai`, `plafon`,
`pi`, and `e`.

```ngp
impor matematika minangka math
omong(math.akar(81))
omong(math.pi)
```

Built-in functions include `dawane`, `rentang`, `angka`, `teks`, `jinis`,
`mutlak`, `minimal`, `maksimal`, and `jumlah`.

## Files

Use `bukak(path)` to read UTF-8 text or pass `"w"`/`"a"` to write or append.
File methods are `waca()`, `waca_baris()`, `tulis(value)`, and `tutup()`.
Any still-open file handles are closed when the program finishes.

```ngp
file = bukak("cathetan.txt", "w")
file.tulis("Sugeng rawuh")
file.tutup()

file = bukak("cathetan.txt")
omong(file.waca())
file.tutup()
```

## Functions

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
