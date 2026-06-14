"""
Grover's Search Algorithm — PennyLane
=====================================
Same algorithm, expressed in PennyLane. Returns exact probabilities so you can
see the amplitude amplification cleanly, and plots probability vs iteration count
(showing the famous "over-rotation" if you do too many iterations).

All images are saved into ./images/ (local to this folder).
"""

import os
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pennylane as qml
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR    = os.path.join(SCRIPT_DIR, "images")
os.makedirs(IMG_DIR, exist_ok=True)

N_QUBITS = 3
TARGET   = 5                       # |101>
N_STATES = 2 ** N_QUBITS
OPTIMAL  = max(1, round(math.pi / 4 * math.sqrt(N_STATES)))

dev = qml.device("default.qubit", wires=N_QUBITS)


def oracle(target):
    bits = format(target, f"0{N_QUBITS}b")
    for i, b in enumerate(bits):
        if b == "0":
            qml.PauliX(wires=i)
    qml.ctrl(qml.PauliZ, control=list(range(N_QUBITS - 1)))(wires=N_QUBITS - 1)
    for i, b in enumerate(bits):
        if b == "0":
            qml.PauliX(wires=i)


def diffuser():
    for w in range(N_QUBITS):
        qml.Hadamard(wires=w)
        qml.PauliX(wires=w)
    qml.ctrl(qml.PauliZ, control=list(range(N_QUBITS - 1)))(wires=N_QUBITS - 1)
    for w in range(N_QUBITS):
        qml.PauliX(wires=w)
        qml.Hadamard(wires=w)


@qml.qnode(dev)
def grover(iterations):
    for w in range(N_QUBITS):
        qml.Hadamard(wires=w)
    for _ in range(iterations):
        oracle(TARGET)
        diffuser()
    return qml.probs(wires=range(N_QUBITS))


# ── Run with optimal iterations ───────────────────────────────────────────────
probs = grover(OPTIMAL)
states = [format(i, f"0{N_QUBITS}b") for i in range(N_STATES)]
target_str = format(TARGET, f"0{N_QUBITS}b")

print(f"Target            : |{target_str}⟩")
print(f"Optimal iterations: {OPTIMAL}")
print(f"P(target)         : {probs[TARGET]:.4f} ({probs[TARGET]*100:.1f}%)")
for s, p in zip(states, probs):
    mark = "  ← TARGET" if s == target_str else ""
    print(f"  |{s}⟩ : {p:.4f}{mark}")


# ── Circuit diagram ───────────────────────────────────────────────────────────
fig, ax = qml.draw_mpl(grover)(OPTIMAL)
fig.suptitle(f"Grover's Algorithm — PennyLane  (target |{target_str}⟩)", fontweight="bold")
fig.savefig(os.path.join(IMG_DIR, "grover_pennylane_circuit.png"), dpi=150, bbox_inches="tight")
plt.close(fig)
print("\nCircuit saved → images/grover_pennylane_circuit.png")


# ── Probability bar chart ─────────────────────────────────────────────────────
colors = ["#ED7D31" if s == target_str else "#5B9BD5" for s in states]
fig2, ax2 = plt.subplots(figsize=(10, 5))
ax2.bar(states, probs, color=colors)
ax2.set_xlabel("State"); ax2.set_ylabel("Probability")
ax2.set_title(f"Grover — PennyLane  (target |{target_str}⟩, {OPTIMAL} iterations)")
plt.tight_layout()
fig2.savefig(os.path.join(IMG_DIR, "grover_pennylane_probs.png"), dpi=150)
plt.close(fig2)
print("Probability chart → images/grover_pennylane_probs.png")


# ── Bonus: probability vs number of iterations (over-rotation!) ───────────────
max_iter = 12
p_target = [grover(k)[TARGET] for k in range(max_iter + 1)]

fig3, ax3 = plt.subplots(figsize=(10, 4))
ax3.plot(range(max_iter + 1), p_target, "o-", color="#5B9BD5")
ax3.axvline(OPTIMAL, color="#ED7D31", linestyle="--", label=f"optimal = {OPTIMAL}")
ax3.set_xlabel("Number of Grover iterations")
ax3.set_ylabel("P(target)")
ax3.set_title("Grover over-rotation: more iterations is NOT always better")
ax3.legend()
plt.tight_layout()
fig3.savefig(os.path.join(IMG_DIR, "grover_pennylane_iterations.png"), dpi=150)
plt.close(fig3)
print("Iteration sweep → images/grover_pennylane_iterations.png")
