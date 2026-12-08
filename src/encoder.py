"""Machine code encoder for the educational virtual machine."""

from .errors import AssemblerError

OPCODE_BITS = 6
ADDRESS_BITS = 26
LOAD_OPERAND_BITS = 13
DEFAULT_OPERAND_BITS = 26
BYTE_ORDER = "little"

INSTRUCTION_FORMATS = {
    "load": {
        "opcode": 44,
        "size": 6,
        "c_bits": LOAD_OPERAND_BITS,
    },
    "read": {
        "opcode": 42,
        "size": 8,
        "c_bits": DEFAULT_OPERAND_BITS,
    },
    "write": {
        "opcode": 33,
        "size": 8,
        "c_bits": DEFAULT_OPERAND_BITS,
    },
    "bitreverse": {
        "opcode": 10,
        "size": 8,
        "c_bits": DEFAULT_OPERAND_BITS,
    },
}


def get_instruction_specification(instruction):
    """Validate an instruction and return its format."""
    operation = instruction.get("operation")

    if operation not in INSTRUCTION_FORMATS:
        raise AssemblerError(
            f"Неизвестная команда: {operation}."
        )

    specification = INSTRUCTION_FORMATS[operation]

    if instruction.get("A") != specification["opcode"]:
        raise AssemblerError(
            "Некорректный код операции."
        )

    if instruction.get("size") != specification["size"]:
        raise AssemblerError(
            "Некорректный размер команды."
        )

    return specification


def validate_field(value, bit_width, field_name):
    """Check that a field fits into its bit width."""
    if not isinstance(value, int) or not 0 <= value < (1 << bit_width):
        raise AssemblerError(
            f"Поле {field_name} выходит за "
            "допустимый диапазон."
        )


def pack_fields(fields):
    """Pack validated instruction fields into an integer."""
    machine_code = 0
    bit_offset = 0

    for value, bit_width, field_name in fields:
        validate_field(value, bit_width, field_name)
        machine_code |= value << bit_offset
        bit_offset += bit_width

    return machine_code


def encode_instruction(instruction):
    """Encode one intermediate instruction into machine bytes."""
    specification = get_instruction_specification(instruction)

    fields = (
        (instruction.get("A"), OPCODE_BITS, "A"),
        (instruction.get("B"), ADDRESS_BITS, "B"),
        (instruction.get("C"), specification["c_bits"], "C"),
    )

    machine_code = pack_fields(fields)

    return machine_code.to_bytes(
        specification["size"],
        byteorder=BYTE_ORDER,
    )


def encode_program(instructions):
    """Encode the complete program into a binary sequence."""
    return b"".join(
        encode_instruction(instruction)
        for instruction in instructions
    )
