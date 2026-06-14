"""
Superposition — Qiskit Aer Simulator
Demonstrates single and multi-qubit superposition using Hadamard gates.
Saves circuit diagram + histogram to images/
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
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR    = os.path.join(SCRIPT_DIR, "images")
os.makedirs(IMG_DIR, exist_ok=True)
backend = AerSimulator()


def save_circuit(qc, path, title=""):
    """Save circuit as PNG. Uses mpl drawer if pylatexenc is available,
    otherwise falls back to a text-rendered image (no extra deps needed)."""
    try:
        fig = qc.draw(output="mpl", style="iqp")
        if title:
            fig.suptitle(title, fontweight="bold")
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
    except Exception:
        text = qc.draw(output="text").single_string()
        n_lines = text.count("\n") + 1
        fig, ax = plt.subplots(figsize=(10, max(2, n_lines * 0.4)))
        ax.axis("off")
        if title:
            ax.set_title(title, fontweight="bold")
        ax.text(0.01, 0.99, text, family="monospace", fontsize=11,
                va="top", ha="left", transform=ax.transAxes)
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)


# ── 1-qubit superposition ─────────────────────────────────────────────────────
qc1 = QuantumCircuit(1, 1)
qc1.h(0)
qc1.measure(0, 0)

save_circuit(qc1, os.path.join(IMG_DIR, "superposition_1qubit_circuit.png"),
             title="1-Qubit Superposition — Qiskit Aer")

job = backend.run(transpile(qc1, backend), shots=1024)
counts1 = job.result().get_counts()
print("1-qubit |+⟩ state counts:", counts1)

# ── 3-qubit superposition ─────────────────────────────────────────────────────
qc3 = QuantumCircuit(3, 3)
qc3.h([0, 1, 2])
qc3.measure([0, 1, 2], [0, 1, 2])

save_circuit(qc3, os.path.join(IMG_DIR, "superposition_3qubit_circuit.png"),
             title="3-Qubit Superposition — Qiskit Aer")

job3 = backend.run(transpile(qc3, backend), shots=1024)
counts3 = job3.result().get_counts()
print("3-qubit uniform superposition counts:", counts3)

# ── Plot histograms ───────────────────────────────────────────────────────────
fig3, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

ax1.bar(counts1.keys(), counts1.values(), color="#5B9BD5", width=0.4)
ax1.set_title("1-Qubit: |0⟩+|1⟩ (H gate)")
ax1.set_xlabel("State"); ax1.set_ylabel("Counts")

ax2.bar(counts3.keys(), counts3.values(), color="#ED7D31")
ax2.set_title("3-Qubit: Uniform superposition (8 states)")
ax2.set_xlabel("State"); ax2.set_ylabel("Counts")
ax2.tick_params(axis="x", rotation=45)

plt.suptitle("Superposition — Qiskit Aer Simulator", fontsize=13, fontweight="bold")
plt.tight_layout()
fig3.savefig(os.path.join(IMG_DIR, "superposition_histogram.png"), dpi=150)
plt.close(fig3)

print("\nImages saved:")
print("  images/superposition_1qubit_circuit.png")
print("  images/superposition_3qubit_circuit.png")
print("  images/superposition_histogram.png")
