import builtins
from dataclasses import dataclass

from parser import Assignment, Binary, Call, Conditional, Function, Literal, Parser, Print, Return, Unary, Variable, While


class NgapakRuntimeError(Exception):
    pass


@dataclass
class Environment:
    values: dict
    parent: object = None

    def get(self, name):
        if name in self.values:
            return self.values[name]
        if self.parent is not None:
            return self.parent.get(name)
        raise NameError(f"Variable ora ditemokake: {name}")


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


class Interpreter:
    def __init__(self, max_steps=100_000, input_fn=None, output_fn=None):
        if max_steps < 1:
            raise ValueError("max_steps must be at least 1")
        self.max_steps = max_steps
        self.input_fn = input_fn or builtins.input
        self.output_fn = output_fn or builtins.print
        self.globals = Environment({})
        self.functions = {}
        self.steps = 0

    def run(self, source):
        statements = Parser(source).parse()
        self.steps = 0
        self._execute(statements, self.globals)

    def _execute(self, statements, environment, allow_return=False):
        for statement in statements:
            self._tick(statement.token)
            if isinstance(statement, Assignment):
                environment.values[statement.name] = self._evaluate(statement.expression, environment)
            elif isinstance(statement, Print):
                self.output_fn(
                    *(
                        self._evaluate(expression, environment)
                        for expression in statement.expressions
                    )
                )
            elif isinstance(statement, Conditional):
                branch = statement.then_body if self._evaluate(statement.condition, environment) else statement.else_body
                self._execute(branch, environment, allow_return)
            elif isinstance(statement, While):
                while self._evaluate(statement.condition, environment):
                    self._tick(statement.token)
                    self._execute(statement.body, environment, allow_return)
            elif isinstance(statement, Function):
                self.functions[statement.name] = statement
            elif isinstance(statement, Return):
                if not allow_return:
                    raise self._runtime_error(statement.token, "bali may only be used inside a function")
                raise ReturnSignal(None if statement.expression is None else self._evaluate(statement.expression, environment))

    def _evaluate(self, expression, environment):
        if isinstance(expression, Literal):
            return expression.value
        if isinstance(expression, Variable):
            try:
                return environment.get(expression.name)
            except NameError:
                return expression.name
        if isinstance(expression, Unary):
            value = self._evaluate(expression.operand, environment)
            if not self._is_number(value):
                raise self._runtime_error(expression.token, "Unary operators require numbers")
            if expression.operator == "+":
                return +value
            return -value
        if isinstance(expression, Binary):
            left = self._evaluate(expression.left, environment)
            right = self._evaluate(expression.right, environment)
            operations = {
                "==": lambda: left == right,
                "!=": lambda: left != right,
                ">": lambda: left > right,
                "<": lambda: left < right,
                ">=": lambda: left >= right,
                "<=": lambda: left <= right,
                "+": lambda: left + right,
                "-": lambda: left - right,
                "*": lambda: left * right,
                "/": lambda: left / right,
            }
            try:
                if expression.operator in ("+", "-", "*", "/"):
                    if expression.operator == "+" and isinstance(left, str) and isinstance(right, str):
                        return left + right
                    if not self._is_number(left) or not self._is_number(right):
                        raise TypeError("Mathematical operations require numbers; '+' also accepts two strings")
                return operations[expression.operator]()
            except (TypeError, ZeroDivisionError) as error:
                raise self._runtime_error(expression.token, str(error)) from error
        if isinstance(expression, Call):
            arguments = [self._evaluate(argument, environment) for argument in expression.arguments]
            if expression.name == "takon":
                if arguments:
                    raise self._runtime_error(expression.token, "takon() does not accept arguments")
                return self.input_fn()
            function = self.functions.get(expression.name)
            if function is None:
                raise self._runtime_error(expression.token, f"Function ora ditemokake: {expression.name}")
            if len(arguments) != len(function.parameters):
                raise self._runtime_error(
                    expression.token,
                    f"{expression.name} expects {len(function.parameters)} arguments, got {len(arguments)}",
                )
            local = Environment(dict(zip(function.parameters, arguments)), self.globals)
            try:
                self._execute(function.body, local, allow_return=True)
            except ReturnSignal as result:
                return result.value
            return None
        raise TypeError(f"Unsupported expression: {type(expression).__name__}")

    def _tick(self, token):
        self.steps += 1
        if self.steps > self.max_steps:
            raise self._runtime_error(
                token,
                f"Execution limit of {self.max_steps} statements exceeded (possible infinite loop)",
            )

    @staticmethod
    def _is_number(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    @staticmethod
    def _runtime_error(token, message):
        return NgapakRuntimeError(f"Runtime error at line {token.line}, column {token.column}: {message}")
