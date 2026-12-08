"""Parser for the educational virtual machine assembler."""

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput

from .errors import AssemblySyntaxError

GRAMMAR = r"""
start: (_NL | instruction)*

?instruction: "load" "(" INT "," INT ")" -> load
            | "read" "(" INT "," INT ")" -> read
            | "write" "(" INT "," INT ")" -> write
            | "bitreverse" "(" INT "," INT ")" -> bitreverse

INT: /[0-9]+/

_NL: /\r?\n/

%import common.WS_INLINE
%ignore WS_INLINE
%ignore /#[^\r\n]*/
"""


PARSER = Lark(GRAMMAR, parser="lalr", start="start")

MAX_ADDRESS = (1 << 26) - 1
MAX_CONSTANT = (1 << 13) - 1


def create_instruction(name, opcode, fields, size):
    """Create an instruction in the intermediate representation."""
    address, operand = map(int, fields)

    if address > MAX_ADDRESS:
        raise AssemblySyntaxError(
            f"Адрес команды {name} выходит "
            " за пределы 26 бит."
        )

    operand_limit = MAX_CONSTANT if name == "load" else MAX_ADDRESS

    if operand > operand_limit:
        raise AssemblySyntaxError(
            f"Операнд команды {name} выходит "
            "за допустимый диапазон."
        )

    return {
        "operation": name,
        "A": opcode,
        "B": address,
        "C": operand,
        "size": size,
    }


class InstructionBuilder(Transformer):
    """Convert parsed commands into intermediate instructions."""

    def start(self, instructions):
        """Return all parsed instructions."""
        return list(instructions)

    def load(self, fields):
        return create_instruction("load", 44, fields, 6)

    def read(self, fields):
        return create_instruction("read", 42, fields, 8)

    def write(self, fields):
        return create_instruction("write", 33, fields, 8)

    def bitreverse(self, fields):
        return create_instruction("bitreverse", 10, fields, 8)


def parse_source(source):
    """Parse assembly source into an intermediate representation."""
    try:
        tree = PARSER.parse(source)
        return InstructionBuilder().transform(tree)
    except UnexpectedInput as error:
        context = error.get_context(source).strip()
        message = (
            f"Синтаксическая ошибка: строка "
            f"{error.line}, "
            f"столбец {error.column}."
        )

        if context:
            message += f"\n{context}"

        raise AssemblySyntaxError(message) from error
