"""
Superposition — Real IBM Quantum Hardware
Runs on actual IBM quantum computer using your .env credentials.
Saves circuit diagram + result histogram to images/ (local to this folder)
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
from dotenv import load_dotenv
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime import QiskitRuntimeService, Sampler

load_dotenv()

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR    = os.path.join(SCRIPT_DIR, "images")
os.makedirs(IMG_DIR, exist_ok=True)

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


token    = os.getenv("IBM_QUANTUM_TOKEN")
instance = os.getenv("IBM_QUANTUM_INSTANCE")

if not token:
    raise ValueError("IBM_QUANTUM_TOKEN not found in .env")
if not instance:
    raise ValueError("IBM_QUANTUM_INSTANCE not found in .env")

# ── Connect ───────────────────────────────────────────────────────────────────
print("Connecting to IBM Quantum...")
service = QiskitRuntimeService(
    channel="ibm_cloud",
    token=token,
    instance=instance,
)

# ── List backends ─────────────────────────────────────────────────────────────
print("\nAvailable backends:")
for b in service.backends():
    try:
        if b.status().operational:
            print(f"  - {b.name}")
    except Exception:
        pass

# ── Select least busy real backend ────────────────────────────────────────────
backend = service.least_busy(simulator=False)
print(f"\nSelected backend: {backend.name}")

# ── Build circuit ─────────────────────────────────────────────────────────────
qc = QuantumCircuit(2, 2)
qc.h(0)
qc.h(1)
qc.measure([0, 1], [0, 1])

print("\nCircuit:")
print(qc)

# ── Save circuit diagram ──────────────────────────────────────────────────────
save_circuit(
    qc,
    os.path.join(IMG_DIR, "superposition_ibm_circuit.png"),
    title=f"Superposition — IBM Hardware ({backend.name})",
)
print(f"Circuit saved → images/superposition_ibm_circuit.png")

# ── Transpile and run ─────────────────────────────────────────────────────────
qc_transpiled = transpile(qc, backend)

sampler = Sampler(mode=backend)
job = sampler.run([qc_transpiled], shots=1024)

print(f"\nJob submitted!")
print(f"Job ID: {job.job_id()}")
print("Waiting for result (may take time due to queue)...")

result = job.result()
print("\nResult:")
print(result)

# ── Parse counts ──────────────────────────────────────────────────────────────
try:
    counts = result[0].data.meas.get_counts()
except Exception:
    counts = result[0].data.c.get_counts()

print("Counts:", counts)

# ── Histogram ─────────────────────────────────────────────────────────────────
fig2, ax = plt.subplots(figsize=(8, 5))
ax.bar(counts.keys(), counts.values(), color="#5B9BD5")
ax.set_xlabel("State")
ax.set_ylabel("Counts")
ax.set_title(f"Superposition — IBM Hardware: {backend.name}\n(Real quantum noise visible)")
plt.tight_layout()
fig2.savefig(os.path.join(IMG_DIR, "superposition_ibm_histogram.png"), dpi=150)
plt.close(fig2)
print(f"Histogram saved → images/superposition_ibm_histogram.png")
