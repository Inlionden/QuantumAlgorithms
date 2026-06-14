"""
Quantum Fourier Transform (QFT) — Real IBM Quantum Hardware
============================================================
Runs a QFT → inverse-QFT round trip on a real IBM quantum computer.
On a perfect machine the input is recovered exactly; on real hardware
you will see noise — wrong bitstrings creeping in.

Uses your credentials from .env (IBM_QUANTUM_TOKEN, IBM_QUANTUM_INSTANCE).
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
from dotenv import load_dotenv
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime import QiskitRuntimeService, Sampler

load_dotenv()

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR    = os.path.join(SCRIPT_DIR, "images")
os.makedirs(IMG_DIR, exist_ok=True)

token    = os.getenv("IBM_QUANTUM_TOKEN")
instance = os.getenv("IBM_QUANTUM_INSTANCE")
if not token:
    raise ValueError("IBM_QUANTUM_TOKEN not found in .env")
if not instance:
    raise ValueError("IBM_QUANTUM_INSTANCE not found in .env")

N = 3              # fewer qubits = less noise on real hardware
INPUT_STATE = 5    # |101>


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


def qft(qc, qubits):
    n = len(qubits)
    for j in range(n):
        qc.h(qubits[j])
        for k in range(j + 1, n):
            qc.cp(math.pi / (2 ** (k - j)), qubits[k], qubits[j])
    for i in range(n // 2):
        qc.swap(qubits[i], qubits[n - 1 - i])


def inverse_qft(qc, qubits):
    n = len(qubits)
    for i in range(n // 2):
        qc.swap(qubits[i], qubits[n - 1 - i])
    for j in range(n - 1, -1, -1):
        for k in range(j - 1, -1, -1):
            qc.cp(-math.pi / (2 ** (j - k)), qubits[k], qubits[j])
        qc.h(qubits[j])


# ── Connect ───────────────────────────────────────────────────────────────────
print("Connecting to IBM Quantum...")
service = QiskitRuntimeService(channel="ibm_cloud", token=token, instance=instance)

print("\nAvailable backends:")
for b in service.backends():
    try:
        if b.status().operational:
            print(f"  - {b.name}")
    except Exception:
        pass

backend = service.least_busy(simulator=False)
print(f"\nSelected backend: {backend.name}")


# ── Build QFT → inverse-QFT round-trip circuit ────────────────────────────────
bits = format(INPUT_STATE, f"0{N}b")
qc = QuantumCircuit(N, N)
for i, b in enumerate(bits):
    if b == "1":
        qc.x(i)
qc.barrier()
qft(qc, list(range(N)))
qc.barrier()
inverse_qft(qc, list(range(N)))
qc.measure(range(N), range(N))

print("\nCircuit:")
print(qc.draw(output="text"))

save_circuit(qc, os.path.join(IMG_DIR, "qft_ibm_circuit.png"),
             title=f"QFT round-trip — IBM Hardware ({backend.name}), input |{bits}⟩")
print("Circuit saved → images/qft_ibm_circuit.png")


# ── Transpile and run ─────────────────────────────────────────────────────────
qc_transpiled = transpile(qc, backend, optimization_level=3)
sampler = Sampler(mode=backend)
job = sampler.run([qc_transpiled], shots=1024)

print(f"\nJob submitted!")
print(f"Job ID: {job.job_id()}")
print("Waiting for result (may take time due to queue)...")

result = job.result()
print("\nResult:")
print(result)

try:
    counts = result[0].data.c.get_counts()
except Exception:
    counts = result[0].data.meas.get_counts()
print("Counts:", counts)

# ── Histogram (highlight the correct answer) ──────────────────────────────────
target = bits[::-1]   # Qiskit reverses bit order in measurement strings
top = dict(sorted(counts.items(), key=lambda x: -x[1]))
colors = ["#ED7D31" if k == target else "#5B9BD5" for k in top.keys()]

fig, ax = plt.subplots(figsize=(10, 5))
ax.bar(top.keys(), top.values(), color=colors)
ax.set_xlabel("Measured State")
ax.set_ylabel("Counts")
correct = counts.get(target, 0)
ax.set_title(f"QFT round-trip — IBM {backend.name}\n"
             f"Correct answer |{target}⟩ in orange: {correct}/1024 = {correct/1024*100:.1f}% "
             f"(rest = hardware noise)")
ax.tick_params(axis="x", rotation=45)
plt.tight_layout()
fig.savefig(os.path.join(IMG_DIR, "qft_ibm_histogram.png"), dpi=150)
plt.close(fig)
print("Histogram saved → images/qft_ibm_histogram.png")
