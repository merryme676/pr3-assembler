"""Command-line interface for the educational VM assembler."""

import argparse
import sys
from pathlib import Path

from .encoder import encode_program
from .errors import AssemblerError
from .parser import parse_source


def create_argument_parser():
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Assembler for the educational virtual machine."
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to the assembly source file.",
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Path to the binary output file.",
    )

    parser.add_argument(
        "--test",
        action="store_true",
        help="Display the intermediate representation.",
    )

    return parser


def print_intermediate(instructions):
    """Display instruction fields in a readable format."""
    for index, instruction in enumerate(instructions):
        print(f"Instruction {index + 1}:")
        print(f"  A = {instruction['A']}")
        print(f"  B = {instruction['B']}")
        print(f"  C = {instruction['C']}")
        print(f"  Size = {instruction['size']} bytes")


def print_machine_code(instructions, binary):
    """Display machine code bytes for every instruction."""
    offset = 0

    for index, instruction in enumerate(instructions):
        size = instruction["size"]
        instruction_bytes = binary[offset:offset + size]

        formatted = ", ".join(
            f"0x{byte:02X}" for byte in instruction_bytes
        )

        print(f"Machine code {index + 1}: {formatted}")
        offset += size


def main():
    """Run the assembler command-line application."""
    parser = create_argument_parser()
    args = parser.parse_args()

    try:
        source_path = Path(args.input)
        output_path = Path(args.output)

        source = source_path.read_text(encoding="utf-8")

        instructions = parse_source(source)
        binary = encode_program(instructions)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        output_path.write_bytes(binary)

        if args.test:
            print_intermediate(instructions)
            print_machine_code(instructions, binary)

        print(
            f"Программа успешно собрана. "
            f"Команд: {len(instructions)}."
        )
        print(
            f"Размер бинарного файла: "
            f"{len(binary)} байт."
        )
        print(f"Файл сохранён: {output_path}")

    except (OSError, AssemblerError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
