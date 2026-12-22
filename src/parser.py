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
class MemberCall:
    receiver: object
    name: str
    arguments: list
    token: object


@dataclass
class MemberAccess:
    receiver: object
    name: str
    token: object


@dataclass
class Index:
    receiver: object
    index: object
    token: object


@dataclass
class Slice:
    receiver: object
    start: object
    stop: object
    step: object
    token: object


@dataclass
class ListLiteral:
    elements: list
    token: object


@dataclass
class DictLiteral:
    entries: list
    token: object


@dataclass
class Assignment:
    target: object
    expression: object
    token: object


@dataclass
class ExpressionStatement:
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
class For:
    name: str
    iterable: object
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


@dataclass
class Import:
    module: str
    alias: str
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
        if self._keyword("kanggo"):
            return self._for()
        if self._keyword("gawe"):
            return self._function()
        if self._keyword("impor"):
            return self._import()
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

        expression = self._expression()
        if self._match("EQUAL"):
            if not isinstance(expression, (Variable, Index, Slice)):
                raise NgapakSyntaxError("Invalid assignment target", token.line, token.column)
            return Assignment(expression, self._expression(), token)
        if isinstance(expression, (Call, MemberCall)):
            return ExpressionStatement(expression, token)
        raise NgapakSyntaxError("Expected an assignment or function call", token.line, token.column)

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

    def _for(self):
        token = self._advance()
        name = self._consume("IDENTIFIER", "Expected a loop variable")
        if not self._keyword("ing"):
            current = self._current()
            raise NgapakSyntaxError("Expected 'ing' after loop variable", current.line, current.column)
        self._advance()
        iterable = self._expression()
        return For(name.value, iterable, self._block(), token)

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

    def _import(self):
        token = self._advance()
        module = self._consume("IDENTIFIER", "Expected a module name")
        alias = module.value
        if self._keyword("minangka"):
            self._advance()
            alias = self._consume("IDENTIFIER", "Expected an import alias").value
        return Import(module.value, alias, token)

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
        left = self._prefix()
        while True:
            token = self._current()
            if minimum_precedence <= 4 and token.kind == "LBRACKET":
                self._advance()
                left = self._index_or_slice(left, token)
                continue
            if minimum_precedence <= 4 and token.kind == "DOT":
                self._advance()
                member = self._consume("IDENTIFIER", "Expected a member name")
                if self._match("LPAREN"):
                    left = MemberCall(left, member.value, self._arguments_after_open(), member)
                else:
                    left = MemberAccess(left, member.value, member)
                continue
            if minimum_precedence <= 4 and token.kind == "LPAREN":
                if not isinstance(left, Variable):
                    raise NgapakSyntaxError("Only named functions can be called directly", token.line, token.column)
                self._advance()
                left = Call(left.name, self._arguments_after_open(), left.token)
                continue
            if token.kind != "OPERATOR":
                break
            precedence = self.PRECEDENCE.get(token.value)
            if precedence is None or precedence < minimum_precedence:
                break
            self._advance()
            right = self._expression(precedence + 1)
            left = Binary(left, token.value, right, token)
        return left

    def _prefix(self):
        token = self._current()
        if token.kind == "OPERATOR" and token.value in ("-", "+"):
            self._advance()
            return Unary(token.value, self._expression(4), token)
        if self._match("LPAREN"):
            expression = self._expression()
            self._consume("RPAREN", "Expected ')' after expression")
            return expression
        if token.kind in ("NUMBER", "STRING"):
            self._advance()
            return Literal(token.value, token)
        if token.kind == "IDENTIFIER":
            self._advance()
            if token.value in ("bener", "salah", "kosong"):
                return Literal({"bener": True, "salah": False, "kosong": None}[token.value], token)
            return Variable(token.value, token)
        if self._match("LBRACKET"):
            elements = []
            if not self._check("RBRACKET"):
                elements.append(self._expression())
                while self._match("COMMA"):
                    if self._check("RBRACKET"):
                        break
                    elements.append(self._expression())
            self._consume("RBRACKET", "Expected ']' after list")
            return ListLiteral(elements, token)
        if self._match("LBRACE"):
            entries = []
            if not self._check("RBRACE"):
                while True:
                    key = self._expression()
                    self._consume("COLON", "Expected ':' between dictionary key and value")
                    value = self._expression()
                    entries.append((key, value))
                    if not self._match("COMMA") or self._check("RBRACE"):
                        break
            self._consume("RBRACE", "Expected '}' after dictionary")
            return DictLiteral(entries, token)
        raise NgapakSyntaxError("Expected an expression", token.line, token.column)

    def _index_or_slice(self, receiver, token):
        start = None
        if not self._check("COLON") and not self._check("RBRACKET"):
            start = self._expression()
        if self._match("COLON"):
            stop = None if self._check("COLON") or self._check("RBRACKET") else self._expression()
            step = None
            if self._match("COLON") and not self._check("RBRACKET"):
                step = self._expression()
            self._consume("RBRACKET", "Expected ']' after slice")
            return Slice(receiver, start, stop, step, token)
        if start is None:
            current = self._current()
            raise NgapakSyntaxError("Expected an index or slice", current.line, current.column)
        self._consume("RBRACKET", "Expected ']' after index")
        return Index(receiver, start, token)

    def _arguments_after_open(self):
        arguments = []
        if not self._check("RPAREN"):
            arguments.append(self._expression())
            while self._match("COMMA"):
                if self._check("RPAREN"):
                    break
                arguments.append(self._expression())
        self._consume("RPAREN", "Expected ')' after arguments")
        return arguments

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

    @staticmethod
    def _describe(token):
        return "end of file" if token.kind == "EOF" else repr(token.value)
