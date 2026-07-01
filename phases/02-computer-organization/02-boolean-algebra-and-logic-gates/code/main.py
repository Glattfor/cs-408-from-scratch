"""
Boolean Algebra and Logic Gates — gate primitives, expression parser,
truth-table generator, half-adder, and De Morgan equivalence checker.

Lesson docs: phases/02-computer-organization/02-boolean-algebra-and-logic-gates/docs/en.md
"""

from __future__ import annotations

from itertools import product
from typing import Any


def _as_bit(value: int) -> int:
    if value not in (0, 1):
        raise ValueError(f"Boolean inputs must be 0 or 1, got {value!r}")
    return value


def not_gate(a: int) -> int:
    """Logical NOT."""
    return 1 - _as_bit(a)


def and_gate(a: int, b: int) -> int:
    """Logical AND."""
    return _as_bit(a) & _as_bit(b)


def or_gate(a: int, b: int) -> int:
    """Logical OR."""
    return _as_bit(a) | _as_bit(b)


def xor_gate(a: int, b: int) -> int:
    """Logical XOR — 1 when inputs differ."""
    return _as_bit(a) ^ _as_bit(b)


def nand_gate(a: int, b: int) -> int:
    """Logical NAND — NOT (a AND b)."""
    return 1 - and_gate(a, b)


def nor_gate(a: int, b: int) -> int:
    """Logical NOR — NOT (a OR b)."""
    return 1 - or_gate(a, b)


def half_adder(a: int, b: int) -> tuple[int, int]:
    """Return (sum, carry) for two single-bit inputs."""
    a = _as_bit(a)
    b = _as_bit(b)
    return xor_gate(a, b), and_gate(a, b)


class BooleanExpression:
    """Parse and evaluate a Boolean expression from a small custom language.

    Supported syntax:
        - variables: single-letter names such as a, b, c
        - constants: 0, 1
        - operators: ! (NOT), & (AND), ^ (XOR), | (OR)
        - functions: nand(a,b), nor(a,b)
        - parentheses for grouping

    Operator precedence, high to low: !, &, ^, |.
    """

    _FUNCTIONS = {"nand", "nor"}

    def __init__(self, source: str) -> None:
        self.source = source
        self._tokens = self._tokenize(source)
        self._pos = 0
        self._ast = self._parse_expression()
        if self._peek_kind() != "EOF":
            raise ValueError(
                f"Unexpected trailing token in {source!r}: {self._peek()!r}"
            )
        self.variables = sorted(self._collect_variables(self._ast))

    # ------------------------------------------------------------------ #
    # Lexer
    # ------------------------------------------------------------------ #
    def _tokenize(self, source: str) -> list[tuple[str, Any]]:
        tokens: list[tuple[str, Any]] = []
        i = 0
        while i < len(source):
            char = source[i]
            if char.isspace():
                i += 1
            elif char.isalpha():
                j = i
                while j < len(source) and source[j].isalpha():
                    j += 1
                tokens.append(("NAME", source[i:j]))
                i = j
            elif char.isdigit():
                tokens.append(("CONST", int(char)))
                i += 1
            elif char in "()&|^!,":
                tokens.append((char, char))
                i += 1
            else:
                raise ValueError(f"Invalid character {char!r} in expression {source!r}")
        tokens.append(("EOF", None))
        return tokens

    def _peek(self) -> tuple[str, Any]:
        return self._tokens[self._pos]

    def _peek_kind(self) -> str:
        return self._tokens[self._pos][0]

    def _consume(self, expected: str) -> tuple[str, Any]:
        token = self._peek()
        if token[0] != expected:
            raise ValueError(
                f"Expected {expected!r} but got {token[0]!r} in {self.source!r}"
            )
        self._pos += 1
        return token

    # ------------------------------------------------------------------ #
    # Parser (recursive descent)
    # ------------------------------------------------------------------ #
    def _parse_expression(self) -> tuple[Any, ...]:
        return self._parse_or()

    def _parse_or(self) -> tuple[Any, ...]:
        node = self._parse_xor()
        while self._peek_kind() == "|":
            self._consume("|")
            right = self._parse_xor()
            node = ("or", node, right)
        return node

    def _parse_xor(self) -> tuple[Any, ...]:
        node = self._parse_and()
        while self._peek_kind() == "^":
            self._consume("^")
            right = self._parse_and()
            node = ("xor", node, right)
        return node

    def _parse_and(self) -> tuple[Any, ...]:
        node = self._parse_not()
        while self._peek_kind() == "&":
            self._consume("&")
            right = self._parse_not()
            node = ("and", node, right)
        return node

    def _parse_not(self) -> tuple[Any, ...]:
        if self._peek_kind() == "!":
            self._consume("!")
            return ("not", self._parse_not())
        return self._parse_primary()

    def _parse_primary(self) -> tuple[Any, ...]:
        kind, value = self._peek()
        if kind == "CONST":
            self._consume("CONST")
            return ("const", value)
        if kind == "(":
            self._consume("(")
            node = self._parse_expression()
            self._consume(")")
            return node
        if kind == "NAME":
            self._consume("NAME")
            if value in self._FUNCTIONS and self._peek_kind() == "(":
                self._consume("(")
                left = self._parse_expression()
                self._consume(",")
                right = self._parse_expression()
                self._consume(")")
                return (value, left, right)
            return ("var", value)
        raise ValueError(f"Unexpected token {kind!r} in expression {self.source!r}")

    # ------------------------------------------------------------------ #
    # Evaluation
    # ------------------------------------------------------------------ #
    def evaluate(self, env: dict[str, int]) -> int:
        return self._eval(self._ast, env)

    def _eval(self, node: tuple[Any, ...], env: dict[str, int]) -> int:
        tag = node[0]
        if tag == "const":
            return node[1]
        if tag == "var":
            name = node[1]
            if name not in env:
                raise NameError(f"Undefined variable {name!r} in {self.source!r}")
            return _as_bit(env[name])
        if tag == "not":
            return 1 - self._eval(node[1], env)
        if tag == "and":
            return 1 if self._eval(node[1], env) and self._eval(node[2], env) else 0
        if tag == "or":
            return 1 if self._eval(node[1], env) or self._eval(node[2], env) else 0
        if tag == "xor":
            return 1 if self._eval(node[1], env) != self._eval(node[2], env) else 0
        if tag == "nand":
            return nand_gate(self._eval(node[1], env), self._eval(node[2], env))
        if tag == "nor":
            return nor_gate(self._eval(node[1], env), self._eval(node[2], env))
        raise ValueError(f"Unknown AST node {tag!r}")

    def truth_table(self) -> list[dict[str, int]]:
        """Return every input combination plus the output keyed as `_out`."""
        rows: list[dict[str, int]] = []
        for bits in product((0, 1), repeat=len(self.variables)):
            env = dict(zip(self.variables, bits))
            env["_out"] = self.evaluate(env)
            rows.append(env)
        return rows

    def equivalent(self, other: "BooleanExpression") -> bool:
        """Check equivalence by comparing truth tables over the union of variables."""
        variables = sorted(set(self.variables) | set(other.variables))
        for bits in product((0, 1), repeat=len(variables)):
            env = dict(zip(variables, bits))
            if self.evaluate(env) != other.evaluate(env):
                return False
        return True

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    def _collect_variables(self, node: tuple[Any, ...]) -> set[str]:
        tag = node[0]
        if tag == "var":
            return {node[1]}
        if tag in ("const",):
            return set()
        if tag == "not":
            return self._collect_variables(node[1])
        return self._collect_variables(node[1]) | self._collect_variables(node[2])


def _format_row(row: dict[str, int]) -> str:
    inputs = " ".join(f"{v}={row[v]}" for v in sorted(row) if v != "_out")
    return f"  {inputs} -> out={row['_out']}"


def _demo() -> None:
    print("=== Gate truth tables ===")
    examples = [
        ("NOT", "!a"),
        ("AND", "a & b"),
        ("OR", "a | b"),
        ("XOR", "a ^ b"),
        ("NAND", "nand(a,b)"),
        ("NOR", "nor(a,b)"),
    ]
    for name, expr in examples:
        be = BooleanExpression(expr)
        print(f"\n{name}: {expr}")
        for row in be.truth_table():
            print(_format_row(row))

    print("\n=== Half adder ===")
    for a in (0, 1):
        for b in (0, 1):
            s, c = half_adder(a, b)
            print(f"  a={a} b={b} -> sum={s} carry={c}")

    print("\n=== De Morgan checks ===")
    de_morgan_1a = BooleanExpression("!(a | b)")
    de_morgan_1b = BooleanExpression("!a & !b")
    print(f"  !(a | b)  ==  !a & !b  -> {de_morgan_1a.equivalent(de_morgan_1b)}")

    de_morgan_2a = BooleanExpression("!(a & b)")
    de_morgan_2b = BooleanExpression("!a | !b")
    print(f"  !(a & b)  ==  !a | !b  -> {de_morgan_2a.equivalent(de_morgan_2b)}")

    print("\n=== Full-adder carry preview ===")
    carry = BooleanExpression("(a & b) | (b & c) | (a & c)")
    print(f"Expression: {carry.source}")
    for row in carry.truth_table():
        print(_format_row(row))


def main() -> None:
    _demo()


if __name__ == "__main__":
    main()
