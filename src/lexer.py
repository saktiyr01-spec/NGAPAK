from dataclasses import dataclass


class NgapakSyntaxError(Exception):
    def __init__(self, message, line, column):
        self.line = line
        self.column = column
        super().__init__(f"Syntax error at line {line}, column {column}: {message}")


@dataclass(frozen=True)
class Token:
    kind: str
    value: object
    line: int
    column: int


class Lexer:
    DOUBLE_OPERATORS = {"==", "!=", ">=", "<="}
    SINGLE_TOKENS = {
        "(": "LPAREN",
        ")": "RPAREN",
        "{": "LBRACE",
        "}": "RBRACE",
        "[": "LBRACKET",
        "]": "RBRACKET",
        ",": "COMMA",
        ":": "COLON",
        ".": "DOT",
        ";": "NEWLINE",
        "=": "EQUAL",
        ">": "OPERATOR",
        "<": "OPERATOR",
        "+": "OPERATOR",
        "-": "OPERATOR",
        "*": "OPERATOR",
        "/": "OPERATOR",
    }

    def __init__(self, source):
        self.source = source
        self.index = 0
        self.line = 1
        self.column = 1
        self.tokens = []

    def tokenize(self):
        while self.index < len(self.source):
            char = self.source[self.index]
            if char in " \t\r":
                self._advance()
            elif char == "\n":
                self._add("NEWLINE", "\n")
                self._advance()
            elif char == "#":
                while self.index < len(self.source) and self.source[self.index] != "\n":
                    self._advance()
            elif char == '"':
                self._string()
            elif char.isdigit():
                self._number()
            elif char.isalpha() or char == "_":
                self._identifier()
            else:
                self._operator_or_punctuation()

        self.tokens.append(Token("EOF", None, self.line, self.column))
        return self.tokens

    def _advance(self):
        char = self.source[self.index]
        self.index += 1
        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char

    def _add(self, kind, value, line=None, column=None):
        self.tokens.append(Token(kind, value, line or self.line, column or self.column))

    def _number(self):
        line, column = self.line, self.column
        start = self.index
        while self.index < len(self.source) and self.source[self.index].isdigit():
            self._advance()
        if (
            self.index < len(self.source)
            and self.source[self.index] == "."
            and self.index + 1 < len(self.source)
            and self.source[self.index + 1].isdigit()
        ):
            self._advance()
            while self.index < len(self.source) and self.source[self.index].isdigit():
                self._advance()
        text = self.source[start:self.index]
        self._add("NUMBER", float(text) if "." in text else int(text), line, column)

    def _identifier(self):
        line, column = self.line, self.column
        start = self.index
        while self.index < len(self.source):
            char = self.source[self.index]
            if not (char.isalnum() or char == "_"):
                break
            self._advance()
        self._add("IDENTIFIER", self.source[start:self.index], line, column)

    def _string(self):
        line, column = self.line, self.column
        self._advance()
        chars = []
        while self.index < len(self.source):
            char = self._advance()
            if char == '"':
                self._add("STRING", "".join(chars), line, column)
                return
            if char == "\n":
                raise NgapakSyntaxError("Unterminated string literal", line, column)
            if char == "\\":
                if self.index >= len(self.source):
                    raise NgapakSyntaxError("Incomplete string escape", line, column)
                escaped = self._advance()
                escapes = {
                    '"': '"',
                    "\\": "\\",
                    "n": "\n",
                    "r": "\r",
                    "t": "\t",
                }
                if escaped not in escapes:
                    raise NgapakSyntaxError(
                        f"Unknown string escape: \\{escaped}", line, column
                    )
                chars.append(escapes[escaped])
            else:
                chars.append(char)
        raise NgapakSyntaxError("Unterminated string literal", line, column)

    def _operator_or_punctuation(self):
        line, column = self.line, self.column
        char = self.source[self.index]
        pair = self.source[self.index:self.index + 2]
        if pair in self.DOUBLE_OPERATORS:
            self._advance()
            self._advance()
            self._add("OPERATOR", pair, line, column)
            return
        if char in self.SINGLE_TOKENS:
            kind = self.SINGLE_TOKENS[char]
            self._advance()
            self._add(kind, char, line, column)
            return
        raise NgapakSyntaxError(f"Unexpected character {char!r}", line, column)
