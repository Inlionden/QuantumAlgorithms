# Grover's Search Algorithm

> Finds a marked item in an **unsorted** database of N items in only **~√N** steps
> — a quadratic speedup over the classical ~N/2.

---

## Quick Summary

| | |
|---|---|
| **Problem** | Find the one item `x` where `f(x) = 1` in an unstructured search space |
| **Classical cost** | O(N) — must check items one by one (~N/2 on average) |
| **Quantum cost** | O(√N) — `≈ π/4·√N` Grover iterations |
| **Speedup** | Quadratic |
| **Building blocks** | Oracle (marks target) + Diffuser (amplifies it) |
| **Real-world uses** | Database search, SAT solving, cryptanalysis (e.g. brute-forcing keys) |

See [THEORY.md](THEORY.md) for the geometry and the amplitude-amplification math.

---

## Files

| File | Backend | Needs token? | What it shows |
|------|---------|-------------|---------------|
| `grover_qiskit.py` | Qiskit Aer (local sim) | No | Oracle + diffuser by hand, finds target with ~93% |
| `grover_ibm.py` | Real IBM hardware | **Yes** (`.env`) | Target still wins, but noise leaks in |
| `grover_pennylane.py` | PennyLane (local sim) | No | Exact probabilities + over-rotation sweep |
| `grover_classical.py` | Pure Python | No | The baseline Grover beats; scaling comparison chart |

---

## How to Run

```bash
# Local (no credentials)
python grover_qiskit.py
python grover_pennylane.py
python grover_classical.py

# Real IBM hardware (needs IBM_QUANTUM_TOKEN + IBM_QUANTUM_INSTANCE in .env)
python grover_ibm.py
```

---

## Output Images (saved to `./images/`)

| Image | Description |
|-------|-------------|
| `grover_qiskit_circuit.png` | The full circuit: superposition → oracle → diffuser ×2 |
| `grover_qiskit_histogram.png` | Target |101⟩ in orange dominating (~93%) |
| `grover_pennylane_circuit.png` | PennyLane version of the circuit |
| `grover_pennylane_probs.png` | Exact probabilities — target ≈ 94.5% |
| `grover_pennylane_iterations.png` | **Over-rotation**: P(target) vs iteration count |
| `grover_classical_scaling.png` | Classical N/2 vs Grover √N (log-log) |
| `grover_ibm_circuit.png` | Circuit run on real hardware |
| `grover_ibm_histogram.png` | Real measured results, target + noise |

---

## Key Insight #1: Two Operators, Repeated

Grover is just two steps repeated `≈ π/4·√N` times:

1. **Oracle** — flips the *phase* (sign) of the target state. Invisible to a
   measurement on its own (probabilities unchanged), but it tags the answer.
2. **Diffuser** — "reflects all amplitudes about their average," which converts
   that hidden phase tag into a *taller* probability bar for the target.

Each iteration rotates the state a little closer to the target. After the optimal
number of steps, the target's probability is near 1.

---

## Key Insight #2: More Iterations Is NOT Better

Look at `grover_pennylane_iterations.png`. P(target) rises, peaks at the optimal
count (`≈ π/4·√N`), then **falls again** if you keep going — the state rotates
*past* the target. This is called **over-rotation**. For N = 8 the sweet spot is
exactly 2 iterations.

---

## The Three-Way Comparison

| Backend | P(target) for N=8 | Notes |
|---------|------------------|-------|
| **PennyLane** | 0.9453 (exact) | perfect math |
| **Qiskit Aer** | ~0.926 | perfect gates, finite-shot sampling |
| **IBM hardware** | target wins but lower | real gate/decoherence/readout noise |

The gap between PennyLane's clean 94.5% and the IBM result is exactly the cost of
running on a real, noisy quantum device.
