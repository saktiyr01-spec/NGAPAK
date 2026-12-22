from dataclasses import dataclass

from lexer import Lexer, LexerError, Token, TokenType


class ParserError(Exception):
    pass


@dataclass(frozen=True)
class Literal:
    value: object
    line: int
    column: int


@dataclass(frozen=True)
class Variable:
    name: str
    line: int
    column: int


@dataclass(frozen=True)
class Unary:
    operator: Token
    operand: object


@dataclass(frozen=True)
class Binary:
    left: object
    operator: Token
    right: object


@dataclass(frozen=True)
class Assignment:
    name: Token
    expression: object


@dataclass(frozen=True)
class Print:
    expressions: tuple
    token: Token


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    @classmethod
    def from_source(cls, source):
        try:
            tokens = Lexer(source).tokenize()
        except LexerError as error:
            raise ParserError(str(error)) from error
        return cls(tokens)

    def parse(self):
        statements = []
        self._skip_newlines()

        while not self._check(TokenType.EOF):
            statements.append(self._statement())
            if not self._check(TokenType.EOF) and not self._match(
                TokenType.NEWLINE
            ):
                self._error(self._peek(), "Pangarep baris anyar")
            self._skip_newlines()

        return statements

    def _statement(self):
        if (
            self._check(TokenType.IDENTIFIER)
            and self._check_next(TokenType.EQUAL)
        ):
            name = self._advance()
            self._advance()
            return Assignment(name, self._expression())

        if (
            self._check(TokenType.IDENTIFIER)
            and self._peek().lexeme == "omong"
            and self._check_next(TokenType.LEFT_PAREN)
        ):
            token = self._advance()
            self._advance()
            expressions = []
            if not self._check(TokenType.RIGHT_PAREN):
                expressions.append(self._expression())
                while self._match(TokenType.COMMA):
                    expressions.append(self._expression())
            self._consume(TokenType.RIGHT_PAREN, "Pangarep ')' sawise omong")
            return Print(tuple(expressions), token)

        self._error(self._peek(), "Pangarep assignment utawa omong(...)")

    def _expression(self):
        return self._addition()

    def _addition(self):
        expression = self._multiplication()
        while self._match(TokenType.PLUS, TokenType.MINUS):
            operator = self._previous()
            expression = Binary(expression, operator, self._multiplication())
        return expression

    def _multiplication(self):
        expression = self._unary()
        while self._match(TokenType.STAR, TokenType.SLASH):
            operator = self._previous()
            expression = Binary(expression, operator, self._unary())
        return expression

    def _unary(self):
        if self._match(TokenType.MINUS, TokenType.PLUS):
            return Unary(self._previous(), self._unary())
        return self._primary()

    def _primary(self):
        if self._match(TokenType.NUMBER, TokenType.STRING):
            token = self._previous()
            return Literal(token.value, token.line, token.column)
        if self._match(TokenType.IDENTIFIER):
            token = self._previous()
            return Variable(token.lexeme, token.line, token.column)
        if self._match(TokenType.LEFT_PAREN):
            expression = self._expression()
            self._consume(TokenType.RIGHT_PAREN, "Pangarep ')'")
            return expression
        self._error(
            self._peek(),
            "Pangarep angka, teks, jeneng variabel, utawa '('",
        )

    def _consume(self, token_type, message):
        if self._check(token_type):
            return self._advance()
        self._error(self._peek(), message)

    def _match(self, *token_types):
        if any(self._check(token_type) for token_type in token_types):
            self._advance()
            return True
        return False

    def _check(self, token_type):
        return self._peek().type == token_type

    def _check_next(self, token_type):
        if self.current + 1 >= len(self.tokens):
            return False
        return self.tokens[self.current + 1].type == token_type

    def _advance(self):
        if not self._check(TokenType.EOF):
            self.current += 1
        return self._previous()

    def _peek(self):
        return self.tokens[self.current]

    def _previous(self):
        return self.tokens[self.current - 1]

    def _skip_newlines(self):
        while self._match(TokenType.NEWLINE):
            pass

    def _error(self, token, message):
        raise ParserError(
            f"Baris {token.line}, kolom {token.column}: {message}"
        )
