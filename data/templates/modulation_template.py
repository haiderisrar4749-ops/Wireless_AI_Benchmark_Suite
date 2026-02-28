"""Generate parameterized modulation tasks."""

from __future__ import annotations

import math


def generate() -> list[dict]:
    tasks = []

    # Shannon capacity at different bandwidths and SNRs
    for bw_mhz, snr_db in [(1, 5), (5, 10), (10, 20), (20, 25), (40, 30)]:
        snr_lin = 10 ** (snr_db / 10)
        capacity = bw_mhz * math.log2(1 + snr_lin)
        tasks.append({
            "task_id": f"gen_mod_shannon_{bw_mhz}mhz_{snr_db}db",
            "category": "modulation",
            "task_type": "math_problem",
            "difficulty": "easy",
            "prompt": (
                f"Calculate the Shannon channel capacity in Mbps for a {bw_mhz} MHz channel "
                f"with an SNR of {snr_db} dB. Use C = B * log2(1 + SNR_linear)."
            ),
            "expected_answer": {
                "numeric_value": round(capacity, 2),
                "unit": "Mbps",
                "tolerance_percent": 3,
            },
            "tags": ["shannon", "capacity", "generated"],
        })

    # Spectral efficiency for different modulation+code rate combos
    for mod_order, mod_name, code_rate in [
        (2, "BPSK", 0.5),
        (4, "QPSK", 0.5),
        (4, "QPSK", 0.75),
        (16, "16QAM", 0.5),
        (16, "16QAM", 0.75),
        (64, "64QAM", 0.75),
        (256, "256QAM", 0.85),
    ]:
        se = math.log2(mod_order) * code_rate
        tasks.append({
            "task_id": f"gen_mod_se_{mod_name.lower()}_r{int(code_rate*100)}",
            "category": "modulation",
            "task_type": "math_problem",
            "difficulty": "easy",
            "prompt": (
                f"Calculate the spectral efficiency in bits/s/Hz for {mod_name} modulation "
                f"(order M={mod_order}) with a code rate of {code_rate}. "
                f"Spectral efficiency = log2(M) * code_rate."
            ),
            "expected_answer": {
                "numeric_value": round(se, 4),
                "unit": "bits/s/Hz",
                "tolerance_percent": 1,
            },
            "tags": ["spectral_efficiency", "generated", mod_name.lower()],
        })

    return tasks
