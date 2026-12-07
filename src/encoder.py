"""Machine code encoder for the educational virtual machine."""

from .errors import AssemblerError


INSTRUCTION_FORMATS = {
    "load": {
        "opcode": 44,
        "size": 6,
        "c_bits": 13,
    },
    "read": {
        "opcode": 42,
        "size": 8,
        "c_bits": 26,
    },
    "write": {
        "opcode": 33,
        "size": 8,
        "c_bits": 26,
    },
    "bitreverse": {
        "opcode": 10,
        "size": 8,
        "c_bits": 26,
    },
}


def encode_instruction(instruction):
    """Encode one intermediate instruction into machine bytes."""
    operation = instruction.get("operation")

    if operation not in INSTRUCTION_FORMATS:
        raise AssemblerError(
            f"Неизвестная команда: {operation}."
        )

    specification = INSTRUCTION_FORMATS[operation]

    opcode = instruction.get("A")
    address = instruction.get("B")
    operand = instruction.get("C")

    if opcode != specification["opcode"]:
        raise AssemblerError("Некорректный код операции.")

    if instruction.get("size") != specification["size"]:
        raise AssemblerError("Некорректный размер команды.")

    fields = (
        (opcode, 6, "A"),
        (address, 26, "B"),
        (operand, specification["c_bits"], "C"),
    )

    machine_code = 0

    bit_offset = 0

    for value, bit_width, field_name in fields:
        if not isinstance(value, int) or not 0 <= value < (1 << bit_width):
            raise AssemblerError(
                f"Поле {field_name} выходит за допустимый диапазон."
            )

        machine_code |= value << bit_offset
        bit_offset += bit_width

    return machine_code.to_bytes(
        specification["size"],
        byteorder="little",
    )


def encode_program(instructions):
    """Encode the complete program into a binary sequence."""
    return b"".join(
        encode_instruction(instruction)
        for instruction in instructions
    )
