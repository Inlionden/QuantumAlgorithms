"""
Classical Search — the baseline Grover beats
=============================================
To appreciate Grover's quadratic speedup, here is the classical version of the
same problem: find a marked item in an unsorted list. Classically you have no
choice but to check items one by one (linear search), needing ~N/2 checks on
average and N in the worst case.

This script measures the average number of classical checks and compares it to
Grover's ~√N, then saves a scaling comparison chart.

All images are saved into ./images/ (local to this folder).
"""

import os
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import math
import random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR    = os.path.join(SCRIPT_DIR, "images")
os.makedirs(IMG_DIR, exist_ok=True)

N_QUBITS = 3
TARGET   = 5
N = 2 ** N_QUBITS


def classical_search(n_items, target, trials=2000):
    """Average number of checks for linear search over a shuffled list."""
    total = 0
    for _ in range(trials):
        items = list(range(n_items))
        random.shuffle(items)
        for i, item in enumerate(items, start=1):
            if item == target:
                total += i
                break
    return total / trials


avg_checks = classical_search(N, TARGET)
grover_iters = max(1, round(math.pi / 4 * math.sqrt(N)))

print(f"Search space        : {N} items")
print(f"Target              : item {TARGET}")
print(f"Classical avg checks: {avg_checks:.1f}  (theory: {(N+1)/2:.1f})")
print(f"Classical worst case: {N}")
print(f"Grover iterations   : {grover_iters}  (≈ √N)")
print(f"Speedup factor      : ~{avg_checks / grover_iters:.1f}x for this size")


# ── Scaling comparison: classical N/2 vs Grover √N ────────────────────────────
sizes = [2 ** k for k in range(1, 13)]          # 2 .. 4096
classical = [(s + 1) / 2 for s in sizes]
grover    = [max(1, round(math.pi / 4 * math.sqrt(s))) for s in sizes]

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(sizes, classical, "o-", color="#C00000", label="Classical (~N/2 checks)")
ax.plot(sizes, grover,    "o-", color="#5B9BD5", label="Grover (~√N iterations)")
ax.set_xscale("log", base=2)
ax.set_yscale("log")
ax.set_xlabel("Database size N (log scale)")
ax.set_ylabel("Operations needed (log scale)")
ax.set_title("Grover's Quadratic Speedup: Classical N/2 vs Quantum √N")
ax.legend()
ax.grid(True, which="both", alpha=0.3)
plt.tight_layout()
fig.savefig(os.path.join(IMG_DIR, "grover_classical_scaling.png"), dpi=150)
plt.close(fig)
print("\nScaling chart → images/grover_classical_scaling.png")
