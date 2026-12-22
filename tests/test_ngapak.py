import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from interpreter import Interpreter, NgapakError  # noqa: E402
from lexer import Lexer, TokenType  # noqa: E402
from parser import Parser, ParserError  # noqa: E402


class LexerTests(unittest.TestCase):
    def test_scans_float_string_comment_and_newline(self):
        tokens = Lexer('nilai = 1.25 # cathetan\nomong("halo")').tokenize()
        self.assertEqual(
            [token.type for token in tokens],
            [
                TokenType.IDENTIFIER,
                TokenType.EQUAL,
                TokenType.NUMBER,
                TokenType.NEWLINE,
                TokenType.IDENTIFIER,
                TokenType.LEFT_PAREN,
                TokenType.STRING,
                TokenType.RIGHT_PAREN,
                TokenType.EOF,
            ],
        )
        self.assertEqual(tokens[2].value, 1.25)
        self.assertEqual(tokens[6].value, "halo")

    def test_unterminated_string_is_an_error(self):
        with self.assertRaisesRegex(ParserError, "durung ditutup"):
            Parser.from_source('omong("durung rampung)').parse()


class ParserTests(unittest.TestCase):
    def test_math_precedence_and_parentheses(self):
        statements = Parser.from_source(
            "asil = 2 + 3 * (4 - 1)\n"
        ).parse()
        interpreter = Interpreter()
        interpreter._execute(statements[0])
        self.assertEqual(interpreter.variables["asil"], 11)

    def test_rejects_unknown_statement_with_source_location(self):
        with self.assertRaisesRegex(ParserError, "Baris 2, kolom 1"):
            Parser.from_source("omong(1)\nkiwa").parse()


class InterpreterTests(unittest.TestCase):
    def run_program(self, source):
        output = io.StringIO()
        interpreter = Interpreter(
            output=lambda *values: print(*values, file=output)
        )
        interpreter.run(source)
        return output.getvalue()

    def test_variables_strings_numbers_and_arithmetic(self):
        self.assertEqual(
            self.run_program(
                'jeneng = "Yanaz"\n'
                "cacah = 2\n"
                "pecahan = 2.5\n"
                "omong(jeneng)\n"
                "omong(cacah * 3 + 1)\n"
                "omong(pecahan / 2)\n"
                'omong("Halo, " + jeneng)\n'
            ),
            "Yanaz\n7\n1.25\nHalo, Yanaz\n",
        )

    def test_precedence_and_signed_numbers(self):
        self.assertEqual(
            self.run_program("omong(-2 + 3 * 4)\nomong((2 + 3) * 4)\n"),
            "10\n20\n",
        )

    def test_comments_and_multiple_print_arguments(self):
        self.assertEqual(
            self.run_program(
                "# komentar baris\n"
                "angka = 4 # komentar ing pungkasan\n"
                'omong("angka:", angka)\n'
                "omong()\n"
            ),
            "angka: 4\n\n",
        )

    def test_division_by_zero_and_unknown_variable_are_errors(self):
        for source, message in (
            ("omong(4 / 0)\n", "dibagi nol"),
            ("omong(oraAna)\n", "Variabel durung ana"),
        ):
            with self.subTest(source=source):
                with self.assertRaisesRegex(NgapakError, message):
                    Interpreter(output=lambda *_: None).run(source)

    def test_assignment_updates_variable_and_string_escapes_are_interpreted(self):
        self.assertEqual(
            self.run_program(
                'teks = "baris\\nkapindho"\n'
                "cacah = 1\n"
                "cacah = cacah + 1\n"
                "omong(teks)\n"
                "omong(cacah)\n"
            ),
            "baris\nkapindho\n2\n",
        )

    def test_non_numeric_math_is_an_error(self):
        with self.assertRaisesRegex(NgapakError, "Operasi matematika"):
            Interpreter(output=lambda *_: None).run(
                'omong("loro" - 1)\n'
            )

    def test_cli_reports_errors_and_returns_nonzero(self):
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".ngp"
        ) as program_file:
            program_file.write("omong(oraAna)\n")
            program_file.flush()
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "src" / "main.py"),
                    program_file.name,
                ],
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("NGAPAK Error:", result.stderr)

    def test_cli_executes_example(self):
        result = subprocess.run(
            [
                sys.executable,
                str(ROOT / "src" / "main.py"),
                str(ROOT / "examples" / "halo.ngp"),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Halo, dunia!", result.stdout)


if __name__ == "__main__":
    unittest.main()
