# Quantum Fourier Transform (QFT)

> The QFT is the quantum version of the Discrete Fourier Transform (DFT).
> It is the **core engine** behind Shor's Algorithm and Quantum Phase Estimation.

---

## Quick Summary

| | |
|---|---|
| **What it does** | Maps the computational basis into the Fourier (frequency) basis |
| **Why it matters** | Exponentially faster than the classical FFT *for amplitudes stored in a quantum state* |
| **Gates used** | Hadamard (H) + controlled phase rotations (CP) + SWAPs |
| **Classical cost** | FFT: O(n·2ⁿ) |
| **Quantum cost** | QFT: O(n²) gates |
| **Used by** | Shor's Algorithm, Quantum Phase Estimation, HHL |

See [THEORY.md](THEORY.md) for the full math derivation.

---

## Files

| File | Backend | Needs token? | What it shows |
|------|---------|-------------|---------------|
| `qft_qiskit.py` | Qiskit Aer (local sim) | No | Builds QFT by hand, exact statevector, round-trip test |
| `qft_ibm.py` | Real IBM hardware | **Yes** (`.env`) | QFT → QFT⁻¹ round trip; noise visible as wrong answers |
| `qft_pennylane.py` | PennyLane (local sim) | No | Built-in `qml.QFT`, exact amplitudes (ground truth) |

---

## How to Run

```bash
# Local simulators (no credentials)
python qft_qiskit.py
python qft_pennylane.py

# Real IBM hardware (needs IBM_QUANTUM_TOKEN + IBM_QUANTUM_INSTANCE in .env)
python qft_ibm.py
```

---

## Output Images (saved to `./images/`)

| Image | Description |
|-------|-------------|
| `qft_qiskit_circuit.png` | The hand-built QFT circuit (H + CP + SWAP) |
| `qft_qiskit_statevector.png` | Output probabilities (uniform) + phases (the real info) |
| `qft_pennylane_circuit.png` | PennyLane's `qml.QFT` template |
| `qft_pennylane_statevector.png` | Exact amplitudes — the ground truth |
| `qft_ibm_circuit.png` | The round-trip circuit run on real hardware |
| `qft_ibm_histogram.png` | Measured results — correct answer in orange, noise in blue |

---

## Key Insight: Where Does the Information Go?

After a QFT, **all output states have equal probability (1/N)**.
That looks like the information was destroyed — but it wasn't.

👉 The information moves into the **phases** of the amplitudes, not their magnitudes.
That's why `qft_qiskit_statevector.png` shows a *flat* probability bar chart but a
*structured* phase chart. Algorithms like Shor's and Phase Estimation are clever
ways of converting those hidden phases back into measurable bitstrings.

---

## A Note on Phase Differences (Qiskit vs PennyLane)

If you run both scripts you'll notice the **phases don't match** even though both
compute "the QFT of |5⟩". This is **not a bug** — it's because Qiskit and PennyLane
use opposite **qubit-ordering (endianness)** conventions:

- Qiskit: qubit 0 is the *least* significant bit
- PennyLane: wire 0 is the *most* significant bit

The probabilities (all 1/16) are identical; only the phase labelling differs.
The round-trip test (`QFT → QFT⁻¹ = identity`) passes in both, which is the real
correctness check.

---

## The Three-Way Comparison (the whole point of this repo)

| Backend | Probabilities | Notes |
|---------|--------------|-------|
| **PennyLane** | exactly 1/16 each | perfect math, no sampling |
| **Qiskit Aer** | ≈ 1/16 each | perfect gates, but finite-shot sampling noise |
| **IBM hardware** | correct answer dominates but noise leaks in | real gate errors + decoherence + readout error |

Run all three and compare the images to *see* the difference between theory,
ideal simulation, and a real quantum computer.
