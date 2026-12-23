"""Tests for player names."""

import pytest

from d3_schools import (
    ascii_fold,
    clean_name,
    match_player,
    player_key,
    repair,
    split_suffix,
    suffix_last,
)

JONESES = ["Robert Jones", "Robert Jones Jr."]


def test_repair_leaves_correct_text_and_other_types():
    assert repair("José Peña") == "José Peña"
    assert repair("DedÃ³s") == "Dedós"
    assert repair(None) is None


def test_ascii_fold_keeps_letters_that_have_no_accent_to_remove():
    assert ascii_fold("Łđæœß Øystein Æ") == "Ldaeoess Oystein AE"


@pytest.mark.parametrize(
    "name, key",
    [
        ("Erik Sjøstedt", "erik sjostedt"),
        ("Santiago DedÃ³s", "santiago dedos"),
        ("Maria Peña", "maria pena"),
        ("D'Angelo Smith", "dangelo smith"),
        ("D\u2019Angelo Smith", "dangelo smith"),
        ("Jr. Dean Yellen", "dean yellen"),
        ("Ann-Marie Li", "ann marie li"),
        ("Ann\u2013Marie Li", "ann marie li"),
        ("Ann/Marie Li", "ann marie li"),
        ("Mesut Ã–zil", "mesut ozil"),
        ("", ""),
        ("-.'", ""),
    ],
)
def test_player_key(name, key):
    assert player_key(name) == key


@pytest.mark.parametrize(
    "text, name",
    [
        ("01 Black,Bruce", "Bruce Black"),
        ("11 - Jackson Black - F", "Jackson Black"),
        ("JOHN SMITH III", "John Smith III"),
    ],
)
def test_clean_name(text, name):
    assert clean_name(text) == name


def test_split_suffix():
    assert split_suffix("Robert Jones, Jr.") == ("Robert Jones", "jr")


@pytest.mark.parametrize("name", ["V AJ Moniz", "Jr. Holland"])
def test_suffix_last_leaves_an_initial_and_a_nickname(name):
    assert suffix_last(name) == name


@pytest.mark.parametrize(
    "name, roster, expected",
    [
        ("Robert Jones Jr", JONESES, ("Robert Jones Jr.", 0)),
        ("Jr. Robert Jones", JONESES, ("Robert Jones Jr.", 0)),
        ("ROBERT JONES JR.", JONESES, ("Robert Jones Jr.", 0)),
        ("Robert Jones", JONESES, ("Robert Jones", 0)),
        ("Robert Jones III", JONESES, None),
        ("Robert Jones", ["Robert Jones Jr.", "Robert Jones III"], None),
        ("Robert Jones III", [*JONESES, "Rob Jones"], None),
        ("Robert Jones", ["Robert Jones", "Robert Jones"], None),
        ("Robert Jones III", ["Robert Jones Jr."], ("Robert Jones Jr.", 0)),
        ("JOSÃ‰ LEE", ["José Lee"], ("José Lee", 0)),
        ("Ã–mer Li", ["Omer Li", "Amer Li"], ("Omer Li", 0)),
        ("Cam Morel", ["Cameron Morel"], ("Cameron Morel", 1)),
        ("J. Smith", ["John Smith", "James Smith"], None),
        ("Chris Smith", ["Cam Smith", "Cal Smith", "Chris Smythe"], None),
        ("Jones", ["Al Jones"], ("Al Jones", 2)),
        ("Jon Smyth", ["Jon Smith"], ("Jon Smith", 3)),
        ("Mark Jones", ["Dave Jones"], None),
        ("", JONESES, None),
        ("-.'", JONESES, None),
        ("Zed Li", [""], None),
    ],
)
def test_match_player(name, roster, expected):
    assert match_player(name, roster) == expected


def test_match_player_joins_two_first_names_only_at_rule_4():
    assert match_player("Mark Jones", ["Dave Jones"], weakest_rule=4) == ("Dave Jones", 4)
