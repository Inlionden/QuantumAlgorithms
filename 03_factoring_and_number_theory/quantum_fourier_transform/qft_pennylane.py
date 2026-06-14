"""
Quantum Fourier Transform (QFT) — PennyLane
============================================
PennyLane provides a built-in qml.QFT template. This script applies it to a
known input state and reports the exact output amplitudes (probabilities + phases).

Because PennyLane returns the exact statevector, this is the "ground truth"
to compare against the noisy Qiskit/IBM runs.

All images are saved into ./images/ (local to this folder).
"""

import os
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pennylane as qml
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR    = os.path.join(SCRIPT_DIR, "images")
os.makedirs(IMG_DIR, exist_ok=True)

N = 4
INPUT_STATE = 5    # |0101>

dev = qml.device("default.qubit", wires=N)


@qml.qnode(dev)
def qft_circuit():
    # Prepare |INPUT_STATE>
    bits = format(INPUT_STATE, f"0{N}b")
    for i, b in enumerate(bits):
        if b == "1":
            qml.PauliX(wires=i)
    # Built-in QFT
    qml.QFT(wires=range(N))
    return qml.state()


# ── Run ───────────────────────────────────────────────────────────────────────
state = qft_circuit()
states = [format(i, f"0{N}b") for i in range(2 ** N)]
probs  = np.abs(state) ** 2
phases = np.angle(state)
bits = format(INPUT_STATE, f"0{N}b")

print(f"QFT of |{INPUT_STATE}⟩ = |{bits}⟩:")
for s, p, ph in zip(states, probs, phases):
    print(f"  |{s}⟩  prob={p:.4f}  phase={ph:+.3f} rad")


# ── Circuit diagram (PennyLane drawer needs no pylatexenc) ────────────────────
fig, ax = qml.draw_mpl(qft_circuit)()
fig.suptitle(f"QFT — PennyLane  (input |{bits}⟩)", fontweight="bold")
fig.savefig(os.path.join(IMG_DIR, "qft_pennylane_circuit.png"), dpi=150, bbox_inches="tight")
plt.close(fig)
print("\nCircuit saved → images/qft_pennylane_circuit.png")


# ── Probabilities + phases ────────────────────────────────────────────────────
fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

ax1.bar(states, probs, color="#5B9BD5")
ax1.set_title(f"QFT |{INPUT_STATE}⟩ — Probabilities (uniform: 1/N)")
ax1.set_xlabel("State"); ax1.set_ylabel("Probability")
ax1.tick_params(axis="x", rotation=60)

ax2.bar(states, phases, color="#ED7D31")
ax2.set_title(f"QFT |{INPUT_STATE}⟩ — Phases (encode the frequency)")
ax2.set_xlabel("State"); ax2.set_ylabel("Phase (rad)")
ax2.tick_params(axis="x", rotation=60)

plt.suptitle("Quantum Fourier Transform — PennyLane (exact)", fontsize=13, fontweight="bold")
plt.tight_layout()
fig2.savefig(os.path.join(IMG_DIR, "qft_pennylane_statevector.png"), dpi=150)
plt.close(fig2)
print("Statevector chart → images/qft_pennylane_statevector.png")
