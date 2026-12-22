import io
import sys
import unittest
from pathlib import Path
from unittest.mock import mock_open, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from interpreter import Interpreter, NgapakRuntimeError
from lexer import NgapakSyntaxError


class NgapakTests(unittest.TestCase):
    def run_program(self, source, *, inputs=(), max_steps=100_000):
        output = []
        input_values = iter(inputs)
        interpreter = Interpreter(
            max_steps=max_steps,
            input_fn=lambda: next(input_values),
            output_fn=lambda *values: output.append(
                values[0] if len(values) == 1 else " ".join(map(str, values))
            ),
        )
        interpreter.run(source)
        return output

    def test_existing_program_syntax(self):
        self.assertEqual(
            self.run_program('jeneng = "Yanaz"\nwarisan = Yanaz\nomong("Halo, dunia!")\nomong(jeneng)\nomong(warisan)'),
            ["Halo, dunia!", "Yanaz", "Yanaz"],
        )

    def test_boolean_and_null_values(self):
        self.assertEqual(self.run_program("omong(bener)\nomong(salah)\nomong(kosong)"), [True, False, None])

    def test_all_comparison_operators_and_else(self):
        source = """
a = 2
b = 3
yen a == 2 { omong("eq") }
yen a != b { omong("ne") }
yen b > a { omong("gt") }
yen a < b { omong("lt") }
yen b >= 3 { omong("ge") }
yen a <= 2 { omong("le") }
yen salah { omong("bad") } liyane { omong("else") }
"""
        self.assertEqual(self.run_program(source), ["eq", "ne", "gt", "lt", "ge", "le", "else"])

    def test_nested_conditionals(self):
        source = """
yen bener {
    yen 3 > 2 { omong("nested") }
}
"""
        self.assertEqual(self.run_program(source), ["nested"])

    def test_while_loop_and_nested_loop(self):
        source = """
i = 0
total = 0
sajrone i < 3 {
    j = 0
    sajrone j < 2 {
        total = total + 1
        j = j + 1
    }
    i = i + 1
}
omong(total)
"""
        self.assertEqual(self.run_program(source), [6])

    def test_function_parameters_arguments_and_return(self):
        source = """
gawe tambah(a, b) {
    bali a + b
}
gawe dobel(x) {
    bali tambah(x, x)
}
omong(dobel(4))
"""
        self.assertEqual(self.run_program(source), [8])

    def test_input(self):
        self.assertEqual(self.run_program('jeneng = takon()\nomong(jeneng)', inputs=["Budi"]), ["Budi"])

    def test_execution_limit_stops_infinite_loop(self):
        with self.assertRaisesRegex(NgapakRuntimeError, "Execution limit of 5"):
            self.run_program("sajrone bener { omong(1) }", max_steps=5)

    def test_execution_limit_stops_empty_infinite_loop(self):
        with self.assertRaisesRegex(NgapakRuntimeError, "Execution limit of 5"):
            self.run_program("sajrone bener { }", max_steps=5)

    def test_syntax_error_has_line_and_column(self):
        with self.assertRaisesRegex(NgapakSyntaxError, r"line 2, column 1"):
            self.run_program('omong("ok")\n@')

    def test_cli_reports_syntax_error(self):
        from main import main

        stderr = io.StringIO()
        with patch("sys.argv", ["main.py", "program.ngp"]), patch(
            "builtins.open", mock_open(read_data="yen bener {")
        ), patch("sys.stderr", stderr):
            self.assertEqual(main(), 1)
        self.assertIn("line 1, column", stderr.getvalue())


class EarlierVersionCompatibilityTests(unittest.TestCase):
    def run_program(self, source):
            output = []
            Interpreter(
                output_fn=lambda *values: output.append(
                    " ".join(map(str, values))
                )
            ).run(source)
            return output

    def test_precedence_escapes_comments_and_multiple_print_arguments(self):
            self.assertEqual(
                self.run_program(
                    '# comment\n'
                    'jeneng = "Sari"\n'
                    "total = 2 + 3 * (4 - 1)\n"
                    'omong("Jeneng:", jeneng) # trailing comment\n'
                    'omong("baris\\nkapindho")\n'
                    "omong(total / 2)\n"
                ),
                ["Jeneng: Sari", "baris\nkapindho", "5.5"],
            )

    def test_empty_print_and_semicolon_separated_statements(self):
            self.assertEqual(
                self.run_program("omong(); cacah = 2; omong(cacah)"),
                ["", "2"],
            )

    def test_invalid_math_and_division_by_zero_are_reported(self):
            for source in ('omong("loro" - 1)', "omong(4 / 0)"):
                with self.subTest(source=source), self.assertRaises(
                    NgapakRuntimeError
                ):
                    self.run_program(source)


if __name__ == "__main__":
    unittest.main()
