"""Tests for the assembly language parser."""

import pytest

from src.errors import AssemblySyntaxError
from src.parser import parse_source


def test_parses_all_four_instructions():
    """Check all instructions from variant 1."""
    source = (
        "load(667, 461)\n"
        "read(694, 633)\n"
        "write(453, 924)\n"
        "bitreverse(450, 991)\n"
    )

    result = parse_source(source)

    assert result == [
        {
            "operation": "load",
            "A": 44,
            "B": 667,
            "C": 461,
            "size": 6,
        },
        {
            "operation": "read",
            "A": 42,
            "B": 694,
            "C": 633,
            "size": 8,
        },
        {
            "operation": "write",
            "A": 33,
            "B": 453,
            "C": 924,
            "size": 8,
        },
        {
            "operation": "bitreverse",
            "A": 10,
            "B": 450,
            "C": 991,
            "size": 8,
        },
    ]


def test_parses_empty_program():
    """Check an empty source file."""
    assert parse_source("") == []


def test_parses_comments():
    """Check that comments are ignored."""
    source = "# Example program\nload(667, 461) # load constant"

    result = parse_source(source)

    assert len(result) == 1
    assert result[0]["operation"] == "load"


@pytest.mark.parametrize(
    "source",
    [
        "unknown(100, 200)",
        "load(667)",
        "read(100, )",
        "write(100, 200",
        "bitreverse(a, b)",
    ],
)
def test_rejects_invalid_instructions(source):
    """Reject invalid assembly syntax."""
    with pytest.raises(AssemblySyntaxError):
        parse_source(source)
