from parser import (
    Assignment,
    Binary,
    Literal,
    Parser,
    ParserError,
    Print,
    Unary,
    Variable,
)


class NgapakError(Exception):
    pass


class Interpreter:
    def __init__(self, output=print):
        self.variables = {}
        self.output = output

    def run(self, source):
        try:
            statements = Parser.from_source(source).parse()
        except ParserError as error:
            raise NgapakError(str(error)) from error

        for statement in statements:
            self._execute(statement)

    def _execute(self, statement):
        if isinstance(statement, Assignment):
            self.variables[statement.name.lexeme] = self._evaluate(
                statement.expression
            )
        elif isinstance(statement, Print):
            values = [
                self._evaluate(expression)
                for expression in statement.expressions
            ]
            self.output(*values)

    def _evaluate(self, expression):
        if isinstance(expression, Literal):
            return expression.value
        if isinstance(expression, Variable):
            if expression.name not in self.variables:
                self._runtime_error(
                    expression,
                    f"Variabel durung ana: {expression.name}",
                )
            return self.variables[expression.name]
        if isinstance(expression, Unary):
            value = self._evaluate(expression.operand)
            if not self._is_number(value):
                self._runtime_error(
                    expression.operator,
                    "Tandha unary mung kanggo angka",
                )
            return value if expression.operator.lexeme == "+" else -value
        if isinstance(expression, Binary):
            left = self._evaluate(expression.left)
            right = self._evaluate(expression.right)
            operator = expression.operator
            if operator.lexeme == "+" and isinstance(left, str) and isinstance(
                right, str
            ):
                return left + right
            if not self._is_number(left) or not self._is_number(right):
                self._runtime_error(
                    operator,
                    "Operasi matematika mbutuhake angka; '+' uga bisa kanggo rong teks",
                )
            if operator.lexeme == "+":
                return left + right
            if operator.lexeme == "-":
                return left - right
            if operator.lexeme == "*":
                return left * right
            if right == 0:
                self._runtime_error(operator, "Ora bisa dibagi nol")
            return left / right
        raise NgapakError("Ekspresi ora dikenal")

    @staticmethod
    def _is_number(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    @staticmethod
    def _runtime_error(location, message):
        raise NgapakError(
            f"Baris {location.line}, kolom {location.column}: {message}"
        )
