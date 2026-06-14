from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
import math

# -----------------------------
# Simple 1-char password test
# -----------------------------
charset = "abc"        # very small set
secret = "b"           # password to find
shots = 1024

# Map chars to indices
target_index = charset.index(secret)
n_states = len(charset)
n_qubits = math.ceil(math.log2(n_states))

# -----------------------------
# Oracle
# -----------------------------
def oracle(qc, target):
    bits = format(target, f"0{n_qubits}b")
    for i, b in enumerate(bits):
        if b == '0':
            qc.x(i)
    qc.h(n_qubits - 1)
    qc.mcx(list(range(n_qubits - 1)), n_qubits - 1)
    qc.h(n_qubits - 1)
    for i, b in enumerate(bits):
        if b == '0':
            qc.x(i)

# -----------------------------
# Diffusion
# -----------------------------
def diffusion(qc):
    qc.h(range(n_qubits))
    qc.x(range(n_qubits))
    qc.h(n_qubits - 1)
    qc.mcx(list(range(n_qubits - 1)), n_qubits - 1)
    qc.h(n_qubits - 1)
    qc.x(range(n_qubits))
    qc.h(range(n_qubits))

# -----------------------------
# Grover Circuit
# -----------------------------
qc = QuantumCircuit(n_qubits, n_qubits)
qc.h(range(n_qubits))

iterations = 1  # √N ≈ 1 for small demo
for _ in range(iterations):
    oracle(qc, target_index)
    diffusion(qc)

qc.measure(range(n_qubits), range(n_qubits))

# -----------------------------
# Run
# -----------------------------
backend = AerSimulator()
job = backend.run(transpile(qc, backend), shots=shots)
counts = job.result().get_counts()

# Decode result
measured = max(counts, key=counts.get)
found_char = charset[int(measured, 2)]

print("Counts:", counts)
print("Found password:", found_char)
