"""Tests for the unit conversion documented in PRD section 8.2."""

import pytest

from hydrostation_tools import __version__, grams_to_millilitres


def test_version_is_exposed() -> None:
    assert __version__ == "0.1.0"


@pytest.mark.parametrize(
    ("grams", "expected_ml"),
    [
        (250.0, 250.0),  # PRD 8.3: regular drink, 1,250 g -> 1,000 g
        (0.0, 0.0),
        (800.0, 800.0),  # PRD 8.3: refill, 600 g -> 1,400 g
    ],
)
def test_grams_convert_to_millilitres(grams: float, expected_ml: float) -> None:
    assert grams_to_millilitres(grams) == pytest.approx(expected_ml)


def test_negative_delta_is_preserved() -> None:
    """Sign is carried through; interpreting it is the event logic's job, not this helper's."""
    assert grams_to_millilitres(-250.0) == pytest.approx(-250.0)
