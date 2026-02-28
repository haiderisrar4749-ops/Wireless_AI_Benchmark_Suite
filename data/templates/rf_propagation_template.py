"""Generate parameterized RF propagation tasks."""

from __future__ import annotations

import math


def generate() -> list[dict]:
    tasks = []

    # FSPL variants at different frequencies and distances
    freq_distance_pairs = [
        (900e6, 500, "900mhz_500m"),
        (1800e6, 200, "1800mhz_200m"),
        (5.8e9, 50, "5800mhz_50m"),
        (28e9, 100, "28ghz_100m"),
        (60e9, 10, "60ghz_10m"),
    ]

    for freq_hz, distance_m, label in freq_distance_pairs:
        c = 3e8
        fspl_db = (
            20 * math.log10(distance_m)
            + 20 * math.log10(freq_hz)
            + 20 * math.log10(4 * math.pi / c)
        )
        tasks.append({
            "task_id": f"gen_rf_fspl_{label}",
            "category": "rf_propagation",
            "task_type": "math_problem",
            "difficulty": "easy",
            "prompt": (
                f"Calculate the Free Space Path Loss (FSPL) in dB for a wireless link "
                f"operating at {freq_hz/1e6:.0f} MHz over a distance of {distance_m} meters. "
                f"Use FSPL(dB) = 20*log10(d) + 20*log10(f) + 20*log10(4*pi/c)."
            ),
            "expected_answer": {
                "numeric_value": round(fspl_db, 2),
                "unit": "dB",
                "tolerance_percent": 2,
            },
            "tags": ["fspl", "generated", label],
        })

    # Log-distance variants with different path loss exponents
    for n, env_name in [(2.0, "free_space"), (2.7, "urban"), (3.5, "dense_urban"), (4.0, "indoor_obstructed")]:
        d0 = 1
        pl_d0 = 38.0
        d = 300
        pl = pl_d0 + 10 * n * math.log10(d / d0)
        tasks.append({
            "task_id": f"gen_rf_logdist_{env_name}",
            "category": "rf_propagation",
            "task_type": "math_problem",
            "difficulty": "medium",
            "prompt": (
                f"Calculate the path loss using the Log-Distance model for a {env_name.replace('_', ' ')} "
                f"environment at d={d}m. Parameters: n={n}, d0={d0}m, PL(d0)={pl_d0} dB. "
                f"Formula: PL(d) = PL(d0) + 10*n*log10(d/d0)."
            ),
            "expected_answer": {
                "numeric_value": round(pl, 2),
                "unit": "dB",
                "tolerance_percent": 2,
            },
            "tags": ["log_distance", "generated", env_name],
        })

    return tasks
