"""Host-side tooling for HydroStation.

This package holds the parts of HydroStation that must be testable *without*
hardware attached: sensor-trace simulation, calibration analysis, and the pure
event-processing logic required by PRD section 11 (testability).

Nothing here talks to a device. Firmware lives in ``firmware/``.
"""

__version__ = "0.1.0"

#: Density assumption for water at typical room conditions (PRD section 8.2).
#: Approximately 1 g of water occupies 1 mL. Every value derived from this is an
#: *estimate* and must be labeled as such in UI and documentation -- a scale
#: cannot verify that removed water was swallowed.
GRAMS_PER_MILLILITRE = 1.0


def grams_to_millilitres(grams: float) -> float:
    """Convert a mass delta in grams to an estimated volume in millilitres.

    The result is an estimate, not a measurement of fluid consumed.
    """
    return grams / GRAMS_PER_MILLILITRE


__all__ = ["GRAMS_PER_MILLILITRE", "__version__", "grams_to_millilitres"]
