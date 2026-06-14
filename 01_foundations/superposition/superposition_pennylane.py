"""
Superposition — PennyLane
Demonstrates superposition using Hadamard gates and shows probability distributions.
Saves circuit diagram + probability charts to images/
"""

import os
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")   # allow unicode (|0⟩) on Windows console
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

# ── 1-qubit superposition ─────────────────────────────────────────────────────
dev1 = qml.device("default.qubit", wires=1)

@qml.qnode(dev1)
def circuit_1qubit():
    qml.Hadamard(wires=0)
    return qml.probs(wires=0)

probs1 = circuit_1qubit()
print("1-qubit probabilities  |0⟩:", probs1[0], " |1⟩:", probs1[1])

fig1, ax1 = qml.draw_mpl(circuit_1qubit)()
fig1.suptitle("1-Qubit Superposition — PennyLane", fontweight="bold")
fig1.savefig(os.path.join(IMG_DIR, "superposition_pl_1qubit_circuit.png"), dpi=150, bbox_inches="tight")
plt.close(fig1)

# ── 3-qubit uniform superposition ─────────────────────────────────────────────
dev3 = qml.device("default.qubit", wires=3)

@qml.qnode(dev3)
def circuit_3qubit():
    for w in range(3):
        qml.Hadamard(wires=w)
    return qml.probs(wires=[0, 1, 2])

probs3 = circuit_3qubit()
states = [format(i, "03b") for i in range(8)]
print("\n3-qubit probabilities:")
for s, p in zip(states, probs3):
    print(f"  |{s}⟩ : {p:.4f}")

fig2, ax2 = qml.draw_mpl(circuit_3qubit)()
fig2.suptitle("3-Qubit Superposition — PennyLane", fontweight="bold")
fig2.savefig(os.path.join(IMG_DIR, "superposition_pl_3qubit_circuit.png"), dpi=150, bbox_inches="tight")
plt.close(fig2)

# ── Superposition as function of rotation angle ────────────────────────────────
dev_rot = qml.device("default.qubit", wires=1)

@qml.qnode(dev_rot)
def circuit_rotation(theta):
    qml.RY(theta, wires=0)
    return qml.probs(wires=0)

thetas = np.linspace(0, 2 * np.pi, 60)
p0 = [circuit_rotation(t)[0] for t in thetas]
p1 = [circuit_rotation(t)[1] for t in thetas]

fig3, ax3 = plt.subplots(figsize=(10, 4))
ax3.plot(thetas, p0, label="P(|0⟩)", color="#5B9BD5")
ax3.plot(thetas, p1, label="P(|1⟩)", color="#ED7D31")
ax3.set_xlabel("Rotation angle θ")
ax3.set_ylabel("Probability")
ax3.set_title("Superposition via RY rotation — PennyLane")
ax3.legend()
plt.tight_layout()
fig3.savefig(os.path.join(IMG_DIR, "superposition_pl_rotation.png"), dpi=150)
plt.close(fig3)

# ── Probability bar charts ─────────────────────────────────────────────────────
fig4, (axA, axB) = plt.subplots(1, 2, figsize=(14, 5))

axA.bar(["0", "1"], probs1, color=["#5B9BD5", "#ED7D31"], width=0.4)
axA.set_title("1-Qubit |+⟩ State Probabilities")
axA.set_ylabel("Probability")

axB.bar(states, probs3, color="#70AD47")
axB.set_title("3-Qubit Uniform Superposition")
axB.set_ylabel("Probability")
axB.tick_params(axis="x", rotation=45)

plt.suptitle("Superposition — PennyLane", fontsize=13, fontweight="bold")
plt.tight_layout()
fig4.savefig(os.path.join(IMG_DIR, "superposition_pl_histogram.png"), dpi=150)
plt.close(fig4)

print("\nImages saved:")
print("  images/superposition_pl_1qubit_circuit.png")
print("  images/superposition_pl_3qubit_circuit.png")
print("  images/superposition_pl_rotation.png")
print("  images/superposition_pl_histogram.png")
