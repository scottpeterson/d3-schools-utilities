"""Player names: clean them, build a key for comparing them, and match them to a roster."""

import re
import unicodedata
from difflib import SequenceMatcher
from typing import Any, Iterable, List, Optional, Tuple

SUFFIXES = frozenset({"jr", "sr", "ii", "iii", "iv", "v"})

_SUSPECT = re.compile(r"[\u00c2-\u00f4]")
_NO_DECOMPOSITION = str.maketrans(
    {
        "ø": "o", "Ø": "O", "ł": "l", "Ł": "L", "đ": "d", "Đ": "D",
        "æ": "ae", "Æ": "AE", "œ": "oe", "Œ": "OE", "ß": "ss", "ẞ": "SS",
    }
)


def repair(text: Any) -> Any:
    """Decode text correctly when a source read UTF-8 as Latin-1 or Windows-1252.

    A string changes only when its characters, written back as bytes, form valid
    UTF-8. A correct "José" does not. A value that is not a string passes through.
    """
    if not isinstance(text, str) or not _SUSPECT.search(text):
        return text
    raw = bytearray()
    for ch in text:
        # A character below 256 is its own byte (Latin-1). Above, it must be one
        # of the 27 characters that Windows-1252 adds.
        if ord(ch) < 256:
            raw.append(ord(ch))
            continue
        try:
            raw += ch.encode("cp1252")
        except UnicodeError:
            return text
    try:
        return raw.decode("utf-8")
    except UnicodeError:
        return text


def ascii_fold(text: Any) -> str:
    """The text repaired, as ASCII: "Sjøstedt" gives "Sjostedt" and "Dedós" gives "Dedos".

    NFKD does not split letters such as "ø" and "ł", so a table replaces them first.
    """
    fixed = repair(str(text if text is not None else "")).translate(_NO_DECOMPOSITION)
    return unicodedata.normalize("NFKD", fixed).encode("ascii", "ignore").decode()


def _suffix(word: str) -> str:
    """The suffix in lowercase with no period, or "" when the word is not a suffix."""
    bare = word.lower().strip(".,")
    return bare if bare in SUFFIXES else ""


def suffix_last(name: str) -> str:
    """ "Jr. Dean Yellen" as "Dean Yellen Jr.". A nickname such as "Jr. Holland" stays.

    "V" stays in first place, because it can be an initial ("V AJ Moniz").
    """
    words = name.split()
    if len(words) >= 3 and _suffix(words[0]) not in ("", "v"):
        return " ".join(words[1:] + words[:1])
    return name


def clean_name(text: str) -> str:
    """A box score name as first name, last name: "01 Black,Bruce" gives "Bruce Black"."""
    name = " ".join(repair(text).replace("\xa0", " ").split())
    # Rhodes lists "11 - Jackson Black - F".
    name = re.sub(r"\s+-\s+[A-Z](?:/[A-Z])?$", "", name)
    name = re.sub(r"^(?:[A-Z](?:/[A-Z])?\s+)?#?\d+\s+(?:-\s+)?", "", name)
    if "," in name:
        parts = [p.strip() for p in name.split(",") if p.strip()]
        if len(parts) == 2 and _suffix(parts[1]):
            name = " ".join(parts)
        elif len(parts) >= 2:
            # "Smith,John" or "Smith, Jr.,John"
            name = " ".join(parts[-1:] + parts[:-1])
        else:
            name = parts[0] if parts else ""
    if name.isupper():
        name = " ".join(
            word.upper() if _suffix(word) in ("ii", "iii", "iv", "v") else word
            for word in name.title().split()
        )
    return suffix_last(name)


def split_suffix(name: str) -> Tuple[str, str]:
    """The name with no suffix, and the suffix: "Robert Jones, Jr." gives ("Robert Jones", "jr")."""
    words = suffix_last(name).split()
    suffix = ""
    while len(words) > 1 and _suffix(words[-1]):
        suffix = _suffix(words.pop())
    return " ".join(words).rstrip(", "), suffix


def player_key(name: str) -> str:
    """The form of a name to compare: lowercase ASCII letters, single spaces, no suffix."""
    base, _ = split_suffix(repair(name))
    folded = ascii_fold(re.sub(r"[-\u2013/]", " ", base)).lower()
    return " ".join(re.sub(r"[^a-z\s]", "", folded).split())


def _rule(name_key: str, roster_key: str) -> int:
    """The first rule from 1 to 4 that two different keys fit, or 0 for none."""
    name, roster = name_key.split(), roster_key.split()
    same_rest = len(name) > 1 and name[1:] == roster[1:]
    if same_rest and name[0][0] == roster[0][0]:
        return 1  # Cam Morel and Cameron Morel
    if set(name) <= set(roster) or set(roster) <= set(name):
        return 2  # Metin Balta and Metin Yigit Balta, or a last name only
    if SequenceMatcher(None, name_key, roster_key).ratio() >= 0.85:
        return 3  # Jon Smyth and Jon Smith
    if same_rest:
        return 4  # One last name with two different first names
    return 0


def match_player(
    name: str, roster: Iterable[str], weakest_rule: int = 3
) -> Optional[Tuple[str, int]]:
    """The roster name that `name` means, with the number of the rule that matched it.

    Rule 0 is an equal key, and rule 4 is the weakest. When two roster names fit
    equally well, the result is None, because a blank is better than the wrong player.
    Rule 4 can join two brothers, so it runs only with ``weakest_rule=4``.

    This compares one name. Two spellings in one game are two players, and the
    caller makes that check.
    """
    cleaned = clean_name(name)
    key = player_key(cleaned)
    if not key:
        return None
    keyed = [(player_key(r), r) for r in roster]

    equal = [r for k, r in keyed if k == key]
    if len(equal) > 1:
        suffix = split_suffix(cleaned)[1]
        equal = [r for r in equal if split_suffix(r)[1] == suffix]
        return (equal[0], 0) if len(equal) == 1 else None
    if equal:
        return equal[0], 0

    fits: List[Tuple[int, str]] = []
    for roster_key, roster_name in keyed:
        rule = _rule(key, roster_key) if roster_key else 0
        if 1 <= rule <= weakest_rule:
            fits.append((rule, roster_name))
    if not fits:
        return None
    best = min(rule for rule, _ in fits)
    names = [roster_name for rule, roster_name in fits if rule == best]
    return (names[0], best) if len(names) == 1 else None
