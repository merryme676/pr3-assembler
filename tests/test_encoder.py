"""Tests for machine code encoding."""

import pytest
from src.errors import AssemblerError

from src.encoder import encode_instruction, encode_program
from src.parser import parse_source

EXPECTED_PROGRAM_SIZE = 30
LOAD_INSTRUCTION_SIZE = 6
STANDARD_INSTRUCTION_SIZE = 8
ADDRESS_FIELD_BITS = 26
INVALID_OPCODE = 10


def test_encodes_all_specification_instructions():
    """Check all four machine code sequences from the specification."""
    source = """
load(667, 461)
read(694, 633)
write(453, 924)
bitreverse(450, 991)
"""

    expected = bytes.fromhex(
        "EC A6 00 00 CD 01 "
        "AA AD 00 00 79 02 00 00 "
        "61 71 00 00 9C 03 00 00 "
        "8A 70 00 00 DF 03 00 00"
    )

    result = encode_program(parse_source(source))

    assert result == expected
    assert len(result) == EXPECTED_PROGRAM_SIZE


def test_load_instruction_has_six_bytes():
    """Check the size of the load instruction."""
    instruction = parse_source("load(667, 461)")[0]

    result = encode_instruction(instruction)

    assert len(result) == LOAD_INSTRUCTION_SIZE
    assert result == bytes.fromhex("EC A6 00 00 CD 01")


def test_other_instructions_have_eight_bytes():
    """Check the sizes of the remaining instructions."""
    source = """
read(694, 633)
write(453, 924)
bitreverse(450, 991)
"""

    instructions = parse_source(source)

    for instruction in instructions:
        assert (
            len(encode_instruction(instruction))
            == STANDARD_INSTRUCTION_SIZE
        )


def test_rejects_invalid_opcode():
    """Reject an incorrect operation code."""
    instruction = parse_source("load(667, 461)")[0]
    instruction["A"] = INVALID_OPCODE

    with pytest.raises(AssemblerError):
        encode_instruction(instruction)


def test_rejects_out_of_range_fields():
    """Reject values that exceed their bit width."""
    instruction = parse_source("load(667, 461)")[0]
    instruction["B"] = 1 << ADDRESS_FIELD_BITS

    with pytest.raises(AssemblerError):
        encode_instruction(instruction)
