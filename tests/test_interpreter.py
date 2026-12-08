"""Tests for virtual machine execution."""

import pytest

from src.encoder import encode_program
from src.errors import InterpreterError
from src.interpreter import VirtualMachine, reverse_bits
from src.parser import parse_source

EXPECTED_REVERSED_BITS = 0b1011
EXPECTED_MEMORY_VALUE = 11


def test_reverse_bits():
    """Reverse significant bits of a number."""
    assert reverse_bits(0b1101) == EXPECTED_REVERSED_BITS


def test_reverse_bits_zero():
    """Check bit reversal of zero."""
    assert reverse_bits(0) == 0


def test_reverse_bits_rejects_negative():
    """Reject negative values."""
    with pytest.raises(InterpreterError):
        reverse_bits(-5)


def test_bitreverse_writes_result_to_memory():
    """Execute bitreverse and save its result in memory."""
    source = """
load(500, 503)
load(501, 504)
load(504, 13)
bitreverse(500, 501)
"""

    instructions = parse_source(source)
    binary = encode_program(instructions)

    machine = VirtualMachine(binary)
    machine.run()

    assert machine.read_memory(503) == EXPECTED_MEMORY_VALUE
