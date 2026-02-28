"""Generate parameterized link budget tasks."""

from __future__ import annotations

import math


def generate() -> list[dict]:
    tasks = []

    # MAPL (Maximum Allowable Path Loss) variants
    configs = [
        {"name": "lte_macro", "pt": 46, "gt": 18, "gr": 0, "sens": -100, "margin": 10, "losses": 5},
        {"name": "5g_mmwave", "pt": 30, "gt": 24, "gr": 5, "sens": -85, "margin": 15, "losses": 3},
        {"name": "iot_lpwan", "pt": 14, "gt": 2, "gr": 0, "sens": -137, "margin": 8, "losses": 0},
        {"name": "wifi_outdoor", "pt": 24, "gt": 8, "gr": 3, "sens": -80, "margin": 12, "losses": 2},
    ]

    for cfg in configs:
        mapl = cfg["pt"] + cfg["gt"] + cfg["gr"] - cfg["sens"] - cfg["margin"] - cfg["losses"]
        tasks.append({
            "task_id": f"gen_lb_mapl_{cfg['name']}",
            "category": "link_budget",
            "task_type": "math_problem",
            "difficulty": "easy",
            "prompt": (
                f"Calculate the Maximum Allowable Path Loss (MAPL) for a {cfg['name'].replace('_', ' ')} link. "
                f"Parameters: Tx power = {cfg['pt']} dBm, Tx antenna gain = {cfg['gt']} dBi, "
                f"Rx antenna gain = {cfg['gr']} dBi, Rx sensitivity = {cfg['sens']} dBm, "
                f"Fade margin = {cfg['margin']} dB, Additional losses = {cfg['losses']} dB. "
                f"MAPL = Pt + Gt + Gr - Sensitivity - Margin - Losses."
            ),
            "expected_answer": {
                "numeric_value": mapl,
                "unit": "dB",
                "tolerance_percent": 1,
            },
            "tags": ["mapl", "link_budget", "generated", cfg["name"]],
        })

    # Noise floor calculation variants
    for bw_mhz, label in [(1.4, "lte_1p4"), (5, "lte_5"), (20, "lte_20"), (100, "nr_100")]:
        nf_db = 5.0
        k = 1.38e-23
        t = 290
        bw = bw_mhz * 1e6
        noise_floor = 10 * math.log10(k * t * bw) + 30 + nf_db  # +30 for dBm
        tasks.append({
            "task_id": f"gen_lb_noisefloor_{label}",
            "category": "link_budget",
            "task_type": "math_problem",
            "difficulty": "medium",
            "prompt": (
                f"Calculate the receiver noise floor in dBm for a system with "
                f"bandwidth {bw_mhz} MHz and noise figure {nf_db} dB at room temperature (290 K). "
                f"Noise floor = 10*log10(k*T*B) + 30 + NF, where k=1.38e-23 J/K."
            ),
            "expected_answer": {
                "numeric_value": round(noise_floor, 2),
                "unit": "dBm",
                "tolerance_percent": 2,
            },
            "tags": ["noise_floor", "generated", label],
        })

    return tasks
