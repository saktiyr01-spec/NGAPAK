import builtins
import math
from contextlib import ExitStack
from dataclasses import dataclass

from parser import (
    Assignment,
    Binary,
    Call,
    Conditional,
    DictLiteral,
    ExpressionStatement,
    For,
    Function,
    Import,
    Index,
    ListLiteral,
    Literal,
    MemberAccess,
    MemberCall,
    Parser,
    Print,
    Return,
    Slice,
    Unary,
    Variable,
    While,
)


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


@dataclass
class ModuleValue:
    exports: dict


class NgapakFile:
    def __init__(self, handle):
        self.handle = handle

    def call(self, name, arguments):
        if name == "waca" and not arguments:
            return self.handle.read()
        if name == "waca_baris" and not arguments:
            return self.handle.readline()
        if name == "tulis" and len(arguments) == 1:
            return self.handle.write(str(arguments[0]))
        if name == "tutup" and not arguments:
            self.handle.close()
            return None
        raise AttributeError(f"Method ora ditemokake utawa argumen salah: {name}")

    def close(self):
        if not self.handle.closed:
            self.handle.close()


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


class Interpreter:
    MODULES = {
        "matematika": {
            "akar": math.sqrt,
            "sinus": math.sin,
            "kosinus": math.cos,
            "tangen": math.tan,
            "logaritma": math.log,
            "lantai": math.floor,
            "plafon": math.ceil,
            "pi": math.pi,
            "e": math.e,
        }
    }
    STRING_METHODS = {
        "upper",
        "lower",
        "strip",
        "lstrip",
        "rstrip",
        "split",
        "join",
        "replace",
        "startswith",
        "endswith",
        "find",
        "count",
        "capitalize",
        "title",
    }
    LIST_METHODS = {"append", "extend", "pop", "insert", "remove", "sort", "reverse", "copy", "count"}
    DICT_METHODS = {"get", "keys", "values", "items", "update", "pop", "copy", "clear"}
    FILE_METHODS = {"waca", "waca_baris", "tulis", "tutup"}

    def __init__(self, max_steps=100_000, input_fn=None, output_fn=None):
        if max_steps < 1:
            raise ValueError("max_steps must be at least 1")
        self.max_steps = max_steps
        self.input_fn = input_fn or builtins.input
        self.output_fn = output_fn or builtins.print
        self.globals = Environment({})
        self.functions = {}
        self.steps = 0
        self.file_stack = None

    def run(self, source):
        statements = Parser(source).parse()
        self.steps = 0
        try:
            with ExitStack() as file_stack:
                self.file_stack = file_stack
                self._execute(statements, self.globals)
        finally:
            self.file_stack = None

    def _execute(self, statements, environment, allow_return=False):
        for statement in statements:
            self._tick(statement.token)
            if isinstance(statement, Assignment):
                self._assign(statement.target, self._evaluate(statement.expression, environment), environment)
            elif isinstance(statement, ExpressionStatement):
                self._evaluate(statement.expression, environment)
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
            elif isinstance(statement, For):
                iterable = self._evaluate(statement.iterable, environment)
                try:
                    iterator = iter(iterable)
                except TypeError as error:
                    raise self._runtime_error(statement.token, "Nilai ora bisa diulang") from error
                for value in iterator:
                    self._tick(statement.token)
                    environment.values[statement.name] = value
                    self._execute(statement.body, environment, allow_return)
            elif isinstance(statement, Function):
                self.functions[statement.name] = statement
            elif isinstance(statement, Return):
                if not allow_return:
                    raise self._runtime_error(statement.token, "bali may only be used inside a function")
                raise ReturnSignal(None if statement.expression is None else self._evaluate(statement.expression, environment))
            elif isinstance(statement, Import):
                exports = self.MODULES.get(statement.module)
                if exports is None:
                    raise self._runtime_error(statement.token, f"Module ora ditemokake: {statement.module}")
                environment.values[statement.alias] = ModuleValue(exports)

    def _evaluate(self, expression, environment):
        if isinstance(expression, Literal):
            return expression.value
        if isinstance(expression, Variable):
            try:
                return environment.get(expression.name)
            except NameError:
                return expression.name
        if isinstance(expression, ListLiteral):
            return [self._evaluate(element, environment) for element in expression.elements]
        if isinstance(expression, DictLiteral):
            result = {}
            try:
                for key, value in expression.entries:
                    result[self._evaluate(key, environment)] = self._evaluate(value, environment)
            except TypeError as error:
                raise self._runtime_error(expression.token, str(error)) from error
            return result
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
        if isinstance(expression, Index):
            receiver = self._evaluate(expression.receiver, environment)
            index = self._evaluate(expression.index, environment)
            try:
                return receiver[index]
            except (TypeError, IndexError, KeyError) as error:
                raise self._runtime_error(expression.token, str(error)) from error
        if isinstance(expression, Slice):
            receiver = self._evaluate(expression.receiver, environment)
            slice_value = slice(
                self._optional_value(expression.start, environment),
                self._optional_value(expression.stop, environment),
                self._optional_value(expression.step, environment),
            )
            try:
                return receiver[slice_value]
            except (TypeError, ValueError) as error:
                raise self._runtime_error(expression.token, str(error)) from error
        if isinstance(expression, MemberAccess):
            receiver = self._evaluate(expression.receiver, environment)
            if isinstance(receiver, ModuleValue) and expression.name in receiver.exports:
                return receiver.exports[expression.name]
            raise self._runtime_error(expression.token, f"Member ora ditemokake: {expression.name}")
        if isinstance(expression, Call):
            arguments = [self._evaluate(argument, environment) for argument in expression.arguments]
            return self._call(expression.name, arguments, expression.token)
        if isinstance(expression, MemberCall):
            receiver = self._evaluate(expression.receiver, environment)
            arguments = [self._evaluate(argument, environment) for argument in expression.arguments]
            return self._call_member(receiver, expression.name, arguments, expression.token)
        raise TypeError(f"Unsupported expression: {type(expression).__name__}")

    def _call(self, name, arguments, token):
        if name == "takon":
            if arguments:
                raise self._runtime_error(token, "takon() does not accept arguments")
            return self.input_fn()
        if name == "dawane":
            operation = len
        elif name == "rentang":
            operation = range
        elif name == "angka":
            operation = int
        elif name == "teks":
            operation = str
        elif name == "jinis":
            operation = self._language_type
        elif name == "mutlak":
            operation = abs
        elif name == "minimal":
            operation = min
        elif name == "maksimal":
            operation = max
        elif name == "jumlah":
            operation = sum
        elif name == "bukak":
            return self._open_file(arguments, token)
        else:
            function = self.functions.get(name)
            if function is None:
                raise self._runtime_error(token, f"Function ora ditemokake: {name}")
            if len(arguments) != len(function.parameters):
                raise self._runtime_error(
                    token,
                    f"{name} expects {len(function.parameters)} arguments, got {len(arguments)}",
                )
            local = Environment(dict(zip(function.parameters, arguments)), self.globals)
            try:
                self._execute(function.body, local, allow_return=True)
            except ReturnSignal as result:
                return result.value
            return None
        try:
            return operation(*arguments)
        except (TypeError, ValueError, OverflowError) as error:
            raise self._runtime_error(token, str(error)) from error

    def _call_member(self, receiver, name, arguments, token):
        try:
            if isinstance(receiver, ModuleValue):
                operation = receiver.exports.get(name)
                if not callable(operation):
                    raise AttributeError(f"Function ora ditemokake: {name}")
                return operation(*arguments)
            if isinstance(receiver, str) and name in self.STRING_METHODS:
                return getattr(receiver, name)(*arguments)
            if isinstance(receiver, list) and name in self.LIST_METHODS:
                return getattr(receiver, name)(*arguments)
            if isinstance(receiver, dict) and name in self.DICT_METHODS:
                if name in ("keys", "values", "items"):
                    if arguments:
                        raise TypeError(f"{name}() does not accept arguments")
                    return list(getattr(receiver, name)())
                return getattr(receiver, name)(*arguments)
            if isinstance(receiver, NgapakFile) and name in self.FILE_METHODS:
                return receiver.call(name, arguments)
            raise AttributeError(f"Method ora ditemokake: {name}")
        except (
            TypeError,
            ValueError,
            IndexError,
            KeyError,
            AttributeError,
            OSError,
            OverflowError,
            ZeroDivisionError,
        ) as error:
            raise self._runtime_error(token, str(error)) from error

    def _open_file(self, arguments, token):
        if len(arguments) not in (1, 2):
            raise self._runtime_error(token, "bukak() expects a path and optional mode")
        mode = arguments[1] if len(arguments) == 2 else "r"
        if mode not in ("r", "w", "a", "x", "r+", "w+", "a+"):
            raise self._runtime_error(token, f"Mode file ora didhukung: {mode}")
        try:
            file_value = NgapakFile(open(arguments[0], mode, encoding="utf-8"))
        except (TypeError, ValueError, OSError) as error:
            raise self._runtime_error(token, str(error)) from error
        self.file_stack.callback(file_value.close)
        return file_value

    def _assign(self, target, value, environment):
        if isinstance(target, Variable):
            environment.values[target.name] = value
            return
        receiver = self._evaluate(target.receiver, environment)
        if isinstance(target, Index):
            index = self._evaluate(target.index, environment)
        else:
            index = slice(
                self._optional_value(target.start, environment),
                self._optional_value(target.stop, environment),
                self._optional_value(target.step, environment),
            )
        try:
            receiver[index] = value
        except (TypeError, IndexError, KeyError, ValueError) as error:
            raise self._runtime_error(target.token, str(error)) from error

    def _optional_value(self, expression, environment):
        return None if expression is None else self._evaluate(expression, environment)

    @staticmethod
    def _language_type(value):
        if value is None:
            return "kosong"
        if isinstance(value, bool):
            return "bener" if value else "salah"
        if isinstance(value, (int, float)):
            return "angka"
        if isinstance(value, str):
            return "teks"
        if isinstance(value, list):
            return "dhaptar"
        if isinstance(value, dict):
            return "kamus"
        return "obyek"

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
