"""
Grover's Search Algorithm — Qiskit Aer Simulator
=================================================
Grover's algorithm finds a marked item in an unsorted database of N items
in only ~√N steps, versus N/2 on average classically — a quadratic speedup.

This script:
  1. Builds the oracle (marks the target) and the diffuser (amplifies it)
  2. Runs the optimal number of Grover iterations
  3. Saves the circuit diagram + result histogram

All images are saved into ./images/ (local to this folder).
"""

import os
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")   # allow unicode (|0⟩) on Windows console
except Exception:
    pass

import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR    = os.path.join(SCRIPT_DIR, "images")
os.makedirs(IMG_DIR, exist_ok=True)

N_QUBITS = 3       # search space = 2^3 = 8 items
TARGET   = 5       # the item we are looking for, |101>
SHOTS    = 1024


def save_circuit(qc, path, title=""):
    """Robust circuit saver — works with or without pylatexenc."""
    try:
        fig = qc.draw(output="mpl", style="iqp", fold=-1)
        if title:
            fig.suptitle(title, fontweight="bold")
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
    except Exception:
        text = qc.draw(output="text").single_string()
        n_lines = text.count("\n") + 1
        fig, ax = plt.subplots(figsize=(12, max(2, n_lines * 0.4)))
        ax.axis("off")
        if title:
            ax.set_title(title, fontweight="bold")
        ax.text(0.01, 0.99, text, family="monospace", fontsize=10,
                va="top", ha="left", transform=ax.transAxes)
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)


def oracle(qc, n, target):
    """Flip the phase of the |target> state (marks it with a minus sign)."""
    bits = format(target, f"0{n}b")
    for i, b in enumerate(bits):
        if b == "0":
            qc.x(i)
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)     # multi-controlled X = controlled-Z trick
    qc.h(n - 1)
    for i, b in enumerate(bits):
        if b == "0":
            qc.x(i)


def diffuser(qc, n):
    """Grover diffusion operator — reflects amplitudes about their mean."""
    qc.h(range(n))
    qc.x(range(n))
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)
    qc.h(n - 1)
    qc.x(range(n))
    qc.h(range(n))


# ── Build the Grover circuit ──────────────────────────────────────────────────
N = 2 ** N_QUBITS
iterations = max(1, round(math.pi / 4 * math.sqrt(N)))

qc = QuantumCircuit(N_QUBITS, N_QUBITS)
qc.h(range(N_QUBITS))          # uniform superposition over all items
qc.barrier()

for _ in range(iterations):
    oracle(qc, N_QUBITS, TARGET)
    qc.barrier()
    diffuser(qc, N_QUBITS)
    qc.barrier()

qc.measure(range(N_QUBITS), range(N_QUBITS))

print("Circuit:")
print(qc.draw(output="text"))

save_circuit(qc, os.path.join(IMG_DIR, "grover_qiskit_circuit.png"),
             title=f"Grover's Algorithm — Qiskit  (target |{format(TARGET, f'0{N_QUBITS}b')}⟩)")
print("Circuit saved → images/grover_qiskit_circuit.png")


# ── Run ───────────────────────────────────────────────────────────────────────
backend = AerSimulator()
counts = backend.run(transpile(qc, backend), shots=SHOTS).result().get_counts()

target_str = format(TARGET, f"0{N_QUBITS}b")
top = max(counts, key=counts.get)

print(f"\nSearch space   : 2^{N_QUBITS} = {N} items")
print(f"Target         : |{target_str}⟩  (item {TARGET})")
print(f"Grover iters   : {iterations}  (≈ π/4·√N)")
print(f"Classical avg  : ~{N // 2} guesses needed")
print(f"Top result     : |{top}⟩  ({counts[top]}/{SHOTS} = {counts[top]/SHOTS*100:.1f}%)")
print(f"Correct        : {top == target_str}")


# ── Histogram ─────────────────────────────────────────────────────────────────
colors = ["#ED7D31" if k == target_str else "#5B9BD5" for k in counts.keys()]
fig, ax = plt.subplots(figsize=(10, 5))
ax.bar(counts.keys(), counts.values(), color=colors)
ax.set_xlabel("Measured State")
ax.set_ylabel("Counts")
ax.set_title(f"Grover's Algorithm — Qiskit Aer\n"
             f"Target |{target_str}⟩ (orange) found with {counts.get(target_str,0)/SHOTS*100:.1f}% "
             f"in {iterations} iteration(s)")
ax.tick_params(axis="x", rotation=45)
plt.tight_layout()
fig.savefig(os.path.join(IMG_DIR, "grover_qiskit_histogram.png"), dpi=150)
plt.close(fig)
print("Histogram saved → images/grover_qiskit_histogram.png")
