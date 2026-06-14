"""
Grover's Search Algorithm — Real IBM Quantum Hardware
======================================================
Runs Grover's search on a real IBM quantum computer. On a perfect machine the
target state dominates; on real hardware you'll see the target still win, but
with noise leaking probability into the other states.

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

N_QUBITS = 3
TARGET   = 5       # |101>
SHOTS    = 1024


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


def oracle(qc, n, target):
    bits = format(target, f"0{n}b")
    for i, b in enumerate(bits):
        if b == "0":
            qc.x(i)
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)
    qc.h(n - 1)
    for i, b in enumerate(bits):
        if b == "0":
            qc.x(i)


def diffuser(qc, n):
    qc.h(range(n))
    qc.x(range(n))
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)
    qc.h(n - 1)
    qc.x(range(n))
    qc.h(range(n))


# ── Build circuit ─────────────────────────────────────────────────────────────
N = 2 ** N_QUBITS
iterations = max(1, round(math.pi / 4 * math.sqrt(N)))

qc = QuantumCircuit(N_QUBITS, N_QUBITS)
qc.h(range(N_QUBITS))
qc.barrier()
for _ in range(iterations):
    oracle(qc, N_QUBITS, TARGET)
    diffuser(qc, N_QUBITS)
qc.measure(range(N_QUBITS), range(N_QUBITS))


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

print("\nCircuit:")
print(qc.draw(output="text"))

save_circuit(qc, os.path.join(IMG_DIR, "grover_ibm_circuit.png"),
             title=f"Grover — IBM Hardware ({backend.name}), target |{format(TARGET, f'0{N_QUBITS}b')}⟩")
print("Circuit saved → images/grover_ibm_circuit.png")


# ── Transpile and run ─────────────────────────────────────────────────────────
qc_transpiled = transpile(qc, backend, optimization_level=3)
sampler = Sampler(mode=backend)
job = sampler.run([qc_transpiled], shots=SHOTS)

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


# ── Histogram ─────────────────────────────────────────────────────────────────
target_str = format(TARGET, f"0{N_QUBITS}b")[::-1]   # Qiskit reverses bit order
top = dict(sorted(counts.items(), key=lambda x: -x[1]))
colors = ["#ED7D31" if k == target_str else "#5B9BD5" for k in top.keys()]
correct = counts.get(target_str, 0)

fig, ax = plt.subplots(figsize=(10, 5))
ax.bar(top.keys(), top.values(), color=colors)
ax.set_xlabel("Measured State")
ax.set_ylabel("Counts")
ax.set_title(f"Grover — IBM {backend.name}\n"
             f"Target |{target_str}⟩ (orange): {correct}/{SHOTS} = {correct/SHOTS*100:.1f}% "
             f"(rest = hardware noise)")
ax.tick_params(axis="x", rotation=45)
plt.tight_layout()
fig.savefig(os.path.join(IMG_DIR, "grover_ibm_histogram.png"), dpi=150)
plt.close(fig)
print("Histogram saved → images/grover_ibm_histogram.png")
