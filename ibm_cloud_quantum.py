from dotenv import load_dotenv
import os

from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime import QiskitRuntimeService, Sampler

# Load variables from .env
load_dotenv()

# Read credentials
token = os.getenv("IBM_QUANTUM_TOKEN")
instance = os.getenv("IBM_QUANTUM_INSTANCE")

if not token:
    raise ValueError("IBM_QUANTUM_TOKEN not found in .env")

if not instance:
    raise ValueError("IBM_QUANTUM_INSTANCE not found in .env")

print("Connecting to IBM Quantum...")

# Connect to IBM Quantum
service = QiskitRuntimeService(
    channel="ibm_cloud",
    token=token,
    instance=instance
)

# List available backends
print("\nAvailable backends:")
backends = service.backends()

for backend in backends:
    try:
        status = backend.status()
        if status.operational:
            print(f"  - {backend.name}")
    except Exception:
        pass

# Select a backend
backend = service.least_busy(simulator=False)

print(f"\nSelected backend: {backend.name}")

# Create a simple circuit
qc = QuantumCircuit(1, 1)
qc.h(0)
qc.measure(0, 0)

print("\nCircuit:")
print(qc)

# Transpile for backend
qc_transpiled = transpile(qc, backend)

# Run job
sampler = Sampler(mode=backend)

job = sampler.run([qc_transpiled], shots=1024)

print("\nJob submitted!")
print("Job ID:", job.job_id())

# Wait for result
result = job.result()

print("\nResult:")
print(result)