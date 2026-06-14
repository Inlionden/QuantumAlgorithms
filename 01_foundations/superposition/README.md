# Superposition

## What is Superposition?

Superposition is the fundamental quantum property that allows a qubit to exist in a combination of |0⟩ and |1⟩ simultaneously — unlike a classical bit which is always exactly 0 or 1.

A qubit in superposition is written as:

```
|ψ⟩ = α|0⟩ + β|1⟩
```

Where α and β are complex amplitudes satisfying |α|² + |β|² = 1.
When measured, the qubit collapses to |0⟩ with probability |α|² or |1⟩ with probability |β|².

## The Hadamard Gate

The Hadamard (H) gate creates equal superposition from a basis state:

```
H|0⟩ = (|0⟩ + |1⟩) / √2   →  |+⟩ state  (P(0) = P(1) = 0.5)
H|1⟩ = (|0⟩ - |1⟩) / √2   →  |−⟩ state
```

## Files

| File | Description |
|------|-------------|
| `superposition_qiskit.py` | 1 and 3-qubit superposition using Qiskit Aer simulator |
| `superposition_ibm.py` | Runs on real IBM quantum hardware (requires `.env`) |
| `superposition_pennylane.py` | PennyLane version with rotation angle sweep |

## Output Images

All images are saved to the `images/` folder:

| Image | Description |
|-------|-------------|
| `superposition_1qubit_circuit.png` | Circuit diagram — 1 qubit |
| `superposition_3qubit_circuit.png` | Circuit diagram — 3 qubits |
| `superposition_histogram.png` | Measurement histograms (Qiskit) |
| `superposition_ibm_circuit.png` | Circuit diagram on IBM hardware |
| `superposition_ibm_histogram.png` | IBM hardware measurement results |
| `superposition_pl_1qubit_circuit.png` | PennyLane 1-qubit circuit |
| `superposition_pl_3qubit_circuit.png` | PennyLane 3-qubit circuit |
| `superposition_pl_rotation.png` | Probability vs rotation angle |
| `superposition_pl_histogram.png` | PennyLane probability charts |

## How to Run

```bash
# Aer simulator (no credentials needed)
python superposition_qiskit.py

# PennyLane (no credentials needed)
python superposition_pennylane.py

# Real IBM hardware (requires IBM_QUANTUM_TOKEN in .env)
python superposition_ibm.py
```

## Key Concept

| Qubits | States in superposition | Classical equivalent |
|--------|------------------------|----------------------|
| 1 | 2 | 1 bit |
| 2 | 4 | 2 bits |
| 3 | 8 | 3 bits |
| n | 2ⁿ | n bits |

This exponential scaling is the foundation of quantum computational advantage.
