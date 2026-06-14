"""
Quantum Fourier Transform (QFT) — Qiskit Aer Simulator
=======================================================
The QFT is the quantum analogue of the Discrete Fourier Transform.
It is the engine behind Shor's Algorithm and Quantum Phase Estimation.

This script:
  1. Builds a QFT circuit from scratch (Hadamards + controlled phase rotations)
  2. Applies it to a known input state |x>
  3. Saves the circuit diagram + output statevector (probabilities & phases)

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
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit.quantum_info import Statevector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR    = os.path.join(SCRIPT_DIR, "images")
os.makedirs(IMG_DIR, exist_ok=True)

N = 4              # number of qubits
INPUT_STATE = 5    # the integer x we feed in, |0101>


# ── Robust circuit-to-PNG saver (works with or without pylatexenc) ─────────────
def save_circuit(qc, path, title=""):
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


# ── The QFT, built by hand ────────────────────────────────────────────────────
def qft(qc, qubits):
    """Apply the Quantum Fourier Transform to the given qubits, in place."""
    n = len(qubits)
    for j in range(n):
        qc.h(qubits[j])
        for k in range(j + 1, n):
            angle = math.pi / (2 ** (k - j))         # controlled phase R_k
            qc.cp(angle, qubits[k], qubits[j])
    # QFT reverses qubit order — swap them back
    for i in range(n // 2):
        qc.swap(qubits[i], qubits[n - 1 - i])


def inverse_qft(qc, qubits):
    """Apply the inverse QFT (used by Shor / Phase Estimation)."""
    n = len(qubits)
    for i in range(n // 2):
        qc.swap(qubits[i], qubits[n - 1 - i])
    for j in range(n - 1, -1, -1):
        for k in range(j - 1, -1, -1):
            angle = -math.pi / (2 ** (j - k))
            qc.cp(angle, qubits[k], qubits[j])
        qc.h(qubits[j])


# ── Build the circuit ─────────────────────────────────────────────────────────
qc = QuantumCircuit(N)

# Prepare input |INPUT_STATE>
bits = format(INPUT_STATE, f"0{N}b")
for i, b in enumerate(bits):
    if b == "1":
        qc.x(i)
qc.barrier()

qft(qc, list(range(N)))

print("Circuit:")
print(qc.draw(output="text"))

save_circuit(qc, os.path.join(IMG_DIR, "qft_qiskit_circuit.png"),
             title=f"Quantum Fourier Transform — Qiskit  (input |{bits}⟩)")
print("Circuit saved → images/qft_qiskit_circuit.png")


# ── Analyse the output statevector ────────────────────────────────────────────
sv = Statevector(qc)
amps = sv.data
states = [format(i, f"0{N}b") for i in range(2 ** N)]
probs  = np.abs(amps) ** 2
phases = np.angle(amps)

print(f"\nQFT of |{INPUT_STATE}⟩ = |{bits}⟩:")
for s, p, ph in zip(states, probs, phases):
    print(f"  |{s}⟩  prob={p:.4f}  phase={ph:+.3f} rad")


# ── Plot probabilities + phases ───────────────────────────────────────────────
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

ax1.bar(states, probs, color="#5B9BD5")
ax1.set_title(f"QFT |{INPUT_STATE}⟩ — Output Probabilities (all equal: |1/√N|²)")
ax1.set_xlabel("State"); ax1.set_ylabel("Probability")
ax1.tick_params(axis="x", rotation=60)

ax2.bar(states, phases, color="#ED7D31")
ax2.set_title(f"QFT |{INPUT_STATE}⟩ — Output Phases (the information lives here)")
ax2.set_xlabel("State"); ax2.set_ylabel("Phase (rad)")
ax2.tick_params(axis="x", rotation=60)

plt.suptitle("Quantum Fourier Transform — Qiskit Aer", fontsize=13, fontweight="bold")
plt.tight_layout()
fig.savefig(os.path.join(IMG_DIR, "qft_qiskit_statevector.png"), dpi=150)
plt.close(fig)
print("Statevector chart → images/qft_qiskit_statevector.png")


# ── Sanity check: QFT then inverse-QFT should return the original state ────────
qc2 = QuantumCircuit(N, N)
for i, b in enumerate(bits):
    if b == "1":
        qc2.x(i)
qft(qc2, list(range(N)))
inverse_qft(qc2, list(range(N)))
qc2.measure(range(N), range(N))

backend = AerSimulator()
counts = backend.run(transpile(qc2, backend), shots=1024).result().get_counts()
recovered = max(counts, key=counts.get)
print(f"\nRound-trip test  (QFT → QFT⁻¹):")
print(f"  Input     : {bits}")
print(f"  Recovered : {recovered[::-1]}  (Qiskit bit order reversed)")
print(f"  Match     : {recovered[::-1] == bits}")
