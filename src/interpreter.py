"""Interpreter for the educational virtual machine."""

import argparse
import sys
import xml.etree.ElementTree as element_tree
from pathlib import Path

from .errors import InterpreterError

OPCODE_BITS = 6
ADDRESS_BITS = 26
LOAD_OPERAND_BITS = 13
DEFAULT_OPERAND_BITS = 26
BYTE_ORDER = "little"
MAX_ADDRESS = (1 << ADDRESS_BITS) - 1

MIN_BYTE_VALUE = 0
MAX_BYTE_VALUE = 255
OPCODE_PREFIX_SIZE = 6
BIT_MASK_BASE = 1

INSTRUCTION_FORMATS = {
    44: {"operation": "load", "size": 6, "c_bits": LOAD_OPERAND_BITS},
    42: {"operation": "read", "size": 8, "c_bits": DEFAULT_OPERAND_BITS},
    33: {"operation": "write", "size": 8, "c_bits": DEFAULT_OPERAND_BITS},
    10: {"operation": "bitreverse", "size": 8, "c_bits": DEFAULT_OPERAND_BITS},
}


def validate_address(address):
    """Validate a virtual machine memory address."""
    if not isinstance(address, int) or not 0 <= address <= MAX_ADDRESS:
        raise InterpreterError(
            f"Недопустимый адрес памяти: {address}."
        )


def reverse_bits(value):
    """Reverse the significant bits of a non-negative integer."""
    if not isinstance(value, int) or value < 0:
        raise InterpreterError(
            f"Недопустимое значение для bitreverse: "
            f" {value}."
        )

    reversed_value = 0

    while value:
        reversed_value = (reversed_value << 1) | (value & 1)
        value >>= 1

    return reversed_value



def read_code_bytes(memory, address, size, program_size):
    """Read instruction bytes from unified memory."""
    if address + size > program_size:
        raise InterpreterError(
            "Бинарный файл содержит "
            "неполную команду."
        )

    values = [
        memory.get(index, 0)
        for index in range(address, address + size)
    ]

    if any(
        not isinstance(value, int)
        or not MIN_BYTE_VALUE <= value <= MAX_BYTE_VALUE
        for value in values
    ):
        raise InterpreterError(
            "Область команд содержит "
            "некорректные байты."
        )

    return bytes(values)


def decode_instruction(memory, address, program_size):
    """Decode one machine instruction."""
    first_bytes = read_code_bytes(memory, address, 6, program_size)
    first_word = int.from_bytes(first_bytes, BYTE_ORDER)
    opcode = first_word & ((1 << OPCODE_BITS) - 1)

    if opcode not in INSTRUCTION_FORMATS:
        raise InterpreterError(
            f"Неизвестный код операции: {opcode}."
        )

    specification = INSTRUCTION_FORMATS[opcode]
    size = specification["size"]

    instruction_bytes = read_code_bytes(
        memory,
        address,
        size,
        program_size,
    )

    machine_code = int.from_bytes(instruction_bytes, BYTE_ORDER)

    operation = specification["operation"]
    operand_bits = specification["c_bits"]

    instruction = {
        "operation": operation,
        "A": opcode,
        "B": (machine_code >> OPCODE_BITS)
        & ((1 << ADDRESS_BITS) - 1),
        "C": (machine_code >> (OPCODE_BITS + ADDRESS_BITS))
        & ((1 << operand_bits) - 1),
        "size": size,
    }

    return instruction


class VirtualMachine:
    """Execute programs using unified command and data memory."""

    def __init__(self, program):
        """Initialize virtual machine memory."""
        self.memory = {
            address: value
            for address, value in enumerate(program)
        }
        self.program_size = len(program)
        self.program_counter = 0
        self.executed_instructions = 0

    def read_memory(self, address):
        """Read a value from memory."""
        validate_address(address)
        return self.memory.get(address, 0)

    def write_memory(self, address, value):
        """Write a value into memory."""
        validate_address(address)

        if not isinstance(value, int) or value < 0:
            raise InterpreterError(
                f"Недопустимое значение памяти: "
                f"{value}."
            )

        self.memory[address] = value

    def execute_instruction(self, instruction):
        """Execute one decoded instruction."""
        operation = instruction["operation"]
        address = instruction["B"]
        operand = instruction["C"]

        if operation == "load":
            self.write_memory(address, operand)

        elif operation == "read":
            source_address = self.read_memory(operand)
            value = self.read_memory(source_address)
            self.write_memory(address, value)

        elif operation == "write":
            destination = self.read_memory(address)
            value = self.read_memory(operand)
            self.write_memory(destination, value)


        elif operation == "bitreverse":
            source_address = self.read_memory(operand)
            value = self.read_memory(source_address)
            destination = self.read_memory(address)
            result = reverse_bits(value)
            self.write_memory(destination, result)


        else:
            raise InterpreterError(
                f"Неизвестная команда: {operation}."
            )


    def run(self):
        """Execute all instructions in the binary program."""
        while self.program_counter < self.program_size:
            instruction = decode_instruction(
                self.memory,
                self.program_counter,
                self.program_size,
            )

            self.execute_instruction(instruction)
            self.program_counter += instruction["size"]
            self.executed_instructions += 1

        return self.memory


def write_memory_dump(memory, output_path, start, end):
    """Save a selected memory range in XML format."""
    validate_address(start)
    validate_address(end)

    if start > end:
        raise InterpreterError(
            "Начальный адрес не может быть "
            "больше конечного."
        )

    root = element_tree.Element(
        "memory",
        start=str(start),
        end=str(end),
    )

    for address in range(start, end + 1):
        cell = element_tree.SubElement(root, "cell", address=str(address))
        cell.text = str(memory.get(address, 0))

    tree = element_tree.ElementTree(root)
    element_tree.indent(tree, space="    ")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    tree.write(
        output_path,
        encoding="utf-8",
        xml_declaration=True,
    )


def create_argument_parser():
    """Create command-line arguments for the interpreter."""
    parser = argparse.ArgumentParser(
        description="Interpreter for the educational virtual machine."
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to the binary program.",
    )

    parser.add_argument(
        "--dump",
        required=True,
        help="Path to the XML memory dump.",
    )

    parser.add_argument(
        "--start",
        type=int,
        required=True,
        help="First memory address in the dump.",
    )

    parser.add_argument(
        "--end",
        type=int,
        required=True,
        help="Last memory address in the dump.",
    )

    return parser


def main():
    """Run the virtual machine from the command line."""
    parser = create_argument_parser()
    args = parser.parse_args()

    try:
        program = Path(args.input).read_bytes()

        machine = VirtualMachine(program)
        machine.run()

        write_memory_dump(
            machine.memory,
            args.dump,
            args.start,
            args.end,
        )

        print("Программа успешно выполнена.")
        print(
            f"Выполнено команд: "
            f"{machine.executed_instructions}."
        )
        print(f"Дамп памяти сохранён: {args.dump}")

    except (OSError, InterpreterError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
