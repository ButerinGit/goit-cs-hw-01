# -*- coding: utf-8 -*-
# ===== Simple arithmetic interpreter: +, -, *, /, parentheses =====
# One-file solution: Lexer + Parser + Interpreter + REPL

class LexicalError(Exception):
    pass


class ParsingError(Exception):
    pass


class EvalError(Exception):
    pass


class TokenType:
    INTEGER = "INTEGER"
    PLUS = "PLUS"
    MINUS = "MINUS"
    MUL = "MUL"
    DIV = "DIV"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    EOF = "EOF"  # кінець вхідного рядка


class Token:
    def __init__(self, type_, value):
        self.type = type_
        self.value = value

    def __str__(self):
        return f"Token({self.type}, {repr(self.value)})"

    __repr__ = __str__


class Lexer:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.current_char = self.text[self.pos] if self.text else None

    def advance(self):
        """Зсунутись на 1 символ уперед."""
        self.pos += 1
        self.current_char = None if self.pos >= len(self.text) else self.text[self.pos]

    def skip_whitespace(self):
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def integer(self) -> int:
        """Зібрати ціле число (послідовність цифр)."""
        result = ""
        while self.current_char is not None and self.current_char.isdigit():
            result += self.current_char
            self.advance()
        return int(result)

    def get_next_token(self) -> Token:
        """Розбити вхідний рядок на токени по одному за виклик."""
        while self.current_char is not None:

            if self.current_char.isspace():
                self.skip_whitespace()
                continue

            if self.current_char.isdigit():
                return Token(TokenType.INTEGER, self.integer())

            ch = self.current_char
            if ch == '+':
                self.advance()
                return Token(TokenType.PLUS, '+')
            if ch == '-':
                self.advance()
                return Token(TokenType.MINUS, '-')
            if ch == '*':
                self.advance()
                return Token(TokenType.MUL, '*')
            if ch == '/':
                self.advance()
                return Token(TokenType.DIV, '/')
            if ch == '(':
                self.advance()
                return Token(TokenType.LPAREN, '(')
            if ch == ')':
                self.advance()
                return Token(TokenType.RPAREN, ')')

            raise LexicalError(f"Помилка лексичного аналізу біля символу: {repr(ch)}")

        return Token(TokenType.EOF, None)


# ---- AST вузли ----
class AST: ...
class BinOp(AST):
    def __init__(self, left: AST, op: Token, right: AST):
        self.left = left
        self.op = op
        self.right = right

class Num(AST):
    def __init__(self, token: Token):
        self.token = token
        self.value = token.value


class Parser:
    """
    Граматика (EBNF):
      expr   ::= term { ("+" | "-") term }
      term   ::= factor { ("*" | "/") factor }
      factor ::= INTEGER | "(" expr ")" | ("+"|"-") factor    # унарні +/-
    """
    def __init__(self, lexer: Lexer):
        self.lexer = lexer
        self.current_token = self.lexer.get_next_token()

    def error(self, msg="Помилка синтаксичного аналізу"):
        raise ParsingError(msg)

    def eat(self, token_type: str):
        if self.current_token.type == token_type:
            self.current_token = self.lexer.get_next_token()
        else:
            self.error(f"Очікував {token_type}, отримав {self.current_token.type}")

    def factor(self) -> AST:
        """Число, дужки або унарні + / -."""
        tok = self.current_token

        # унарні оператори
        if tok.type == TokenType.PLUS:
            self.eat(TokenType.PLUS)
            node = self.factor()
            return node  # унарний плюс нічого не змінює
        if tok.type == TokenType.MINUS:
            self.eat(TokenType.MINUS)
            # 0 - factor
            return BinOp(left=Num(Token(TokenType.INTEGER, 0)), op=Token(TokenType.MINUS, '-'), right=self.factor())

        if tok.type == TokenType.INTEGER:
            self.eat(TokenType.INTEGER)
            return Num(tok)

        if tok.type == TokenType.LPAREN:
            self.eat(TokenType.LPAREN)
            node = self.expr()
            self.eat(TokenType.RPAREN)
            return node

        self.error("Очікував число або дужки")

    def term(self) -> AST:
        """Множення та ділення мають вищий пріоритет."""
        node = self.factor()
        while self.current_token.type in (TokenType.MUL, TokenType.DIV):
            op = self.current_token
            if op.type == TokenType.MUL:
                self.eat(TokenType.MUL)
            else:
                self.eat(TokenType.DIV)
            node = BinOp(left=node, op=op, right=self.factor())
        return node

    def expr(self) -> AST:
        """Додавання та віднімання."""
        node = self.term()
        while self.current_token.type in (TokenType.PLUS, TokenType.MINUS):
            op = self.current_token
            if op.type == TokenType.PLUS:
                self.eat(TokenType.PLUS)
            else:
                self.eat(TokenType.MINUS)
            node = BinOp(left=node, op=op, right=self.term())
        return node


class Interpreter:
    def __init__(self, parser: Parser):
        self.parser = parser

    def visit(self, node: AST):
        method_name = "visit_" + type(node).__name__
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node: AST):
        raise Exception(f"Немає методу visit_{type(node).__name__}")

    def visit_Num(self, node: Num):
        return node.value

    def visit_BinOp(self, node: BinOp):
        t = node.op.type
        if t == TokenType.PLUS:
            return self.visit(node.left) + self.visit(node.right)
        if t == TokenType.MINUS:
            return self.visit(node.left) - self.visit(node.right)
        if t == TokenType.MUL:
            return self.visit(node.left) * self.visit(node.right)
        if t == TokenType.DIV:
            rhs = self.visit(node.right)
            if rhs == 0:
                raise EvalError("Ділення на нуль")
            # Цілочисне ділення (як у Pascal DIV):
            return self.visit(node.left) // rhs
        raise EvalError(f"Невідомий оператор: {t}")

    def interpret(self):
        tree = self.parser.expr()
        return self.visit(tree)


def main():
    while True:
        try:
            text = input('Введіть вираз (або "exit" для виходу): ')
            if text.strip().lower() == "exit":
                print("Вихід із програми.")
                break
            lexer = Lexer(text)
            parser = Parser(lexer)
            interpreter = Interpreter(parser)
            result = interpreter.interpret()
            print(result)
        except (LexicalError, ParsingError, EvalError) as e:
            print(f"Помилка: {e}")
        except Exception as e:
            print(e)


if __name__ == "__main__":
    main()