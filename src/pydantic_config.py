"""Pydantic configuration for the application."""

from pydantic import BaseModel, ConfigDict


def default_config() -> ConfigDict:
    """Return default Pydantic configuration."""
    return ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        use_enum_values=True,
    )
