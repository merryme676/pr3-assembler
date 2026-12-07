"""Custom exceptions for the assembler and virtual machine."""


class AssemblerError(Exception):
    """Base exception for assembler errors."""


class AssemblySyntaxError(AssemblerError):
    """Raised when assembly source contains invalid syntax."""


class InterpreterError(AssemblerError):
    """Raised when virtual machine execution fails."""

