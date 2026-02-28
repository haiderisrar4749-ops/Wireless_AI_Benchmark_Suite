"""Math utility functions for wireless engineering calculations."""

from __future__ import annotations

import math


def db_to_linear(db: float) -> float:
    """Convert decibels to linear scale."""
    return 10 ** (db / 10)


def linear_to_db(linear: float) -> float:
    """Convert linear scale to decibels."""
    return 10 * math.log10(linear)


def dbm_to_watts(dbm: float) -> float:
    """Convert dBm to watts."""
    return 10 ** ((dbm - 30) / 10)


def watts_to_dbm(watts: float) -> float:
    """Convert watts to dBm."""
    return 10 * math.log10(watts) + 30


def fspl_db(distance_m: float, freq_hz: float) -> float:
    """Calculate Free Space Path Loss in dB."""
    c = 3e8
    return (
        20 * math.log10(distance_m)
        + 20 * math.log10(freq_hz)
        + 20 * math.log10(4 * math.pi / c)
    )
