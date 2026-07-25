"""SQLite identifier validation helpers."""

import re


_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def validate_sql_identifier(identifier: str, kind: str = "SQL identifier") -> str:
    """Return a valid SQLite identifier or raise ValueError."""
    if not isinstance(identifier, str) or not _IDENTIFIER_RE.fullmatch(identifier):
        raise ValueError(
            f"Invalid {kind}: {identifier!r}. "
            "Use letters, digits, and underscores; the first character must be a letter or underscore."
        )
    return identifier
