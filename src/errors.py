"""Custom exceptions for the assembler."""


class AssemblerError(Exception):
    """Base exception for assembler errors."""


class AssemblySyntaxError(AssemblerError):
    """Raised when assembly source contains invalid syntax."""
