from dataclasses import dataclass
from enum import Enum, auto


class LexerError(Exception):
    pass


class TokenType(Enum):
    NUMBER = auto()
    STRING = auto()
    IDENTIFIER = auto()
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    LEFT_PAREN = auto()
    RIGHT_PAREN = auto()
    EQUAL = auto()
    COMMA = auto()
    NEWLINE = auto()
    EOF = auto()


@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str
    value: object
    line: int
    column: int


class Lexer:
    def __init__(self, source):
        self.source = source
        self.tokens = []
        self.start = 0
        self.current = 0
        self.line = 1
        self.column = 1
        self.start_line = 1
        self.start_column = 1

    def tokenize(self):
        while not self._at_end():
            self.start = self.current
            self.start_line = self.line
            self.start_column = self.column
            self._scan_token()

        self.tokens.append(
            Token(TokenType.EOF, "", None, self.line, self.column)
        )
        return self.tokens

    def _scan_token(self):
        char = self._advance()
        simple_tokens = {
            "+": TokenType.PLUS,
            "-": TokenType.MINUS,
            "*": TokenType.STAR,
            "/": TokenType.SLASH,
            "(": TokenType.LEFT_PAREN,
            ")": TokenType.RIGHT_PAREN,
            "=": TokenType.EQUAL,
            ",": TokenType.COMMA,
        }

        if char in simple_tokens:
            self._add_token(simple_tokens[char])
        elif char == "\n":
            self._add_token(TokenType.NEWLINE)
        elif char in " \t\r":
            return
        elif char == "#":
            while not self._at_end() and self._peek() != "\n":
                self._advance()
        elif char == '"':
            self._string()
        elif char.isdigit():
            self._number()
        elif char.isalpha() or char == "_":
            self._identifier()
        else:
            self._error(f"Karakter ora dikenal: {char!r}")

    def _string(self):
        value = []
        escapes = {
            '"': '"',
            "\\": "\\",
            "n": "\n",
            "r": "\r",
            "t": "\t",
        }

        while not self._at_end():
            char = self._advance()
            if char == '"':
                self._add_token(TokenType.STRING, "".join(value))
                return
            if char == "\n":
                self._error("Teks kudu rampung ing siji baris")
            if char == "\\":
                if self._at_end():
                    self._error("Escape teks ora pepak")
                escaped = self._advance()
                if escaped not in escapes:
                    self._error(f"Escape teks ora dikenal: \\{escaped}")
                value.append(escapes[escaped])
            else:
                value.append(char)

        self._error("Teks durung ditutup")

    def _number(self):
        while self._peek().isdigit():
            self._advance()

        is_float = False
        if self._peek() == "." and self._peek_next().isdigit():
            is_float = True
            self._advance()
            while self._peek().isdigit():
                self._advance()

        lexeme = self.source[self.start : self.current]
        value = float(lexeme) if is_float else int(lexeme)
        self._add_token(TokenType.NUMBER, value)

    def _identifier(self):
        while self._peek().isalnum() or self._peek() == "_":
            self._advance()
        self._add_token(
            TokenType.IDENTIFIER,
            self.source[self.start : self.current],
        )

    def _add_token(self, token_type, value=None):
        lexeme = self.source[self.start : self.current]
        self.tokens.append(
            Token(
                token_type,
                lexeme,
                lexeme if value is None else value,
                self.start_line,
                self.start_column,
            )
        )

    def _advance(self):
        char = self.source[self.current]
        self.current += 1
        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char

    def _peek(self):
        if self._at_end():
            return "\0"
        return self.source[self.current]

    def _peek_next(self):
        if self.current + 1 >= len(self.source):
            return "\0"
        return self.source[self.current + 1]

    def _at_end(self):
        return self.current >= len(self.source)

    def _error(self, message):
        raise LexerError(
            f"Baris {self.start_line}, kolom {self.start_column}: {message}"
        )
