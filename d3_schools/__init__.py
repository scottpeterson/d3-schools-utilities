"""d3-schools: canonical D3 school identity clearinghouse."""

from .exceptions import AmbiguousMatchError, DataLoadingError, SchoolNotFoundError
from .models import CONFERENCES, Region, School
from .players import (
    ascii_fold,
    clean_name,
    match_player,
    player_key,
    repair,
    split_suffix,
    suffix_last,
)
from .registry import SchoolRegistry, display_name

__all__ = [
    "CONFERENCES",
    "Region",
    "School",
    "SchoolRegistry",
    "SchoolNotFoundError",
    "AmbiguousMatchError",
    "DataLoadingError",
    "ascii_fold",
    "clean_name",
    "display_name",
    "match_player",
    "player_key",
    "repair",
    "split_suffix",
    "suffix_last",
]
