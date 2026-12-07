"""Tests for machine code encoding."""

import pytest

from src.encoder import encode_instruction, encode_program
from src.errors import AssemblerError
from src.parser import parse_source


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
    assert len(result) == 30


def test_load_instruction_has_six_bytes():
    """Check the size of the load instruction."""
    instruction = parse_source("load(667, 461)")[0]

    result = encode_instruction(instruction)

    assert len(result) == 6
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
        assert len(encode_instruction(instruction)) == 8


def test_rejects_invalid_opcode():
    """Reject an incorrect operation code."""
    instruction = parse_source("load(667, 461)")[0]
    instruction["A"] = 10

    with pytest.raises(AssemblerError):
        encode_instruction(instruction)


def test_rejects_out_of_range_fields():
    """Reject values that exceed their bit width."""
    instruction = parse_source("load(667, 461)")[0]
    instruction["B"] = 1 << 26

    with pytest.raises(AssemblerError):
        encode_instruction(instruction)
