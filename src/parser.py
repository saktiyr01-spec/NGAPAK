from dataclasses import dataclass

from lexer import Lexer, NgapakSyntaxError


@dataclass
class Literal:
    value: object
    token: object


@dataclass
class Variable:
    name: str
    token: object


@dataclass
class Unary:
    operator: str
    operand: object
    token: object


@dataclass
class Binary:
    left: object
    operator: str
    right: object
    token: object


@dataclass
class Call:
    name: str
    arguments: list
    token: object


@dataclass
class Assignment:
    name: str
    expression: object
    token: object


@dataclass
class Print:
    expressions: list
    token: object


@dataclass
class Conditional:
    condition: object
    then_body: list
    else_body: list
    token: object


@dataclass
class While:
    condition: object
    body: list
    token: object


@dataclass
class Function:
    name: str
    parameters: list
    body: list
    token: object


@dataclass
class Return:
    expression: object
    token: object


class Parser:
    PRECEDENCE = {
        "==": 1,
        "!=": 1,
        ">": 1,
        "<": 1,
        ">=": 1,
        "<=": 1,
        "+": 2,
        "-": 2,
        "*": 3,
        "/": 3,
    }

    def __init__(self, source):
        self.tokens = Lexer(source).tokenize()
        self.index = 0

    def parse(self):
        statements = []
        self._skip_newlines()
        while not self._check("EOF"):
            statements.append(self._statement())
            self._skip_newlines()
        return statements

    def _statement(self):
        token = self._current()
        if self._keyword("yen"):
            return self._conditional()
        if self._keyword("sajrone"):
            return self._while()
        if self._keyword("gawe"):
            return self._function()
        if self._keyword("bali"):
            self._advance()
            expression = None if self._at_statement_end() else self._expression()
            return Return(expression, token)
        if self._keyword("omong"):
            self._advance()
            self._consume("LPAREN", "Expected '(' after omong")
            expressions = []
            if not self._check("RPAREN"):
                expressions.append(self._expression())
                while self._match("COMMA"):
                    expressions.append(self._expression())
            self._consume("RPAREN", "Expected ')' after values")
            return Print(expressions, token)
        if token.kind == "IDENTIFIER" and self._peek().kind == "EQUAL":
            self._advance()
            self._advance()
            return Assignment(token.value, self._expression(), token)
        raise NgapakSyntaxError(f"Expected a statement, got {self._describe(token)}", token.line, token.column)

    def _conditional(self):
        token = self._advance()
        condition = self._expression()
        then_body = self._block()
        self._skip_newlines()
        else_body = []
        if self._keyword("liyane"):
            self._advance()
            else_body = self._block()
        return Conditional(condition, then_body, else_body, token)

    def _while(self):
        token = self._advance()
        condition = self._expression()
        return While(condition, self._block(), token)

    def _function(self):
        token = self._advance()
        name = self._consume("IDENTIFIER", "Expected a function name")
        self._consume("LPAREN", "Expected '(' after function name")
        parameters = []
        if not self._check("RPAREN"):
            parameters.append(self._consume("IDENTIFIER", "Expected a parameter name").value)
            while self._match("COMMA"):
                parameters.append(self._consume("IDENTIFIER", "Expected a parameter name").value)
        self._consume("RPAREN", "Expected ')' after parameters")
        return Function(name.value, parameters, self._block(), token)

    def _block(self):
        self._consume("LBRACE", "Expected '{' to start a block")
        body = []
        self._skip_newlines()
        while not self._check("RBRACE") and not self._check("EOF"):
            body.append(self._statement())
            self._skip_newlines()
        self._consume("RBRACE", "Expected '}' to close block")
        return body

    def _expression(self, minimum_precedence=0):
        token = self._current()
        if token.kind == "OPERATOR" and token.value in ("-", "+"):
            self._advance()
            left = Unary(token.value, self._expression(4), token)
        elif self._match("LPAREN"):
            left = self._expression()
            self._consume("RPAREN", "Expected ')' after expression")
        elif token.kind == "NUMBER" or token.kind == "STRING":
            self._advance()
            left = Literal(token.value, token)
        elif token.kind == "IDENTIFIER":
            self._advance()
            if token.value in ("bener", "salah", "kosong"):
                left = Literal({"bener": True, "salah": False, "kosong": None}[token.value], token)
            elif self._match("LPAREN"):
                arguments = []
                if not self._check("RPAREN"):
                    arguments.append(self._expression())
                    while self._match("COMMA"):
                        arguments.append(self._expression())
                self._consume("RPAREN", "Expected ')' after arguments")
                left = Call(token.value, arguments, token)
            else:
                left = Variable(token.value, token)
        else:
            raise NgapakSyntaxError("Expected an expression", token.line, token.column)

        while self._current().kind == "OPERATOR":
            operator = self._current()
            precedence = self.PRECEDENCE.get(operator.value)
            if precedence is None or precedence < minimum_precedence:
                break
            self._advance()
            right = self._expression(precedence + 1)
            left = Binary(left, operator.value, right, operator)
        return left

    def _at_statement_end(self):
        return self._check("NEWLINE") or self._check("RBRACE") or self._check("EOF")

    def _skip_newlines(self):
        while self._match("NEWLINE"):
            pass

    def _keyword(self, value):
        return self._check("IDENTIFIER") and self._current().value == value

    def _check(self, kind):
        return self._current().kind == kind

    def _match(self, kind):
        if self._check(kind):
            self._advance()
            return True
        return False

    def _consume(self, kind, message):
        if self._check(kind):
            return self._advance()
        token = self._current()
        raise NgapakSyntaxError(message, token.line, token.column)

    def _advance(self):
        token = self._current()
        if token.kind != "EOF":
            self.index += 1
        return token

    def _current(self):
        return self.tokens[self.index]

    def _peek(self):
        return self.tokens[min(self.index + 1, len(self.tokens) - 1)]

    @staticmethod
    def _describe(token):
        return "end of file" if token.kind == "EOF" else repr(token.value)
