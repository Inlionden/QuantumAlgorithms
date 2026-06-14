# QFT — The Math

## 1. The Classical DFT

The Discrete Fourier Transform takes a vector of N numbers `x₀ … x_{N-1}` and
produces N new numbers `y₀ … y_{N-1}`:

```
        N-1
y_k  =  Σ   x_j · e^(2πi·jk/N)
        j=0
```

It converts a signal from the **time domain** into the **frequency domain**.
The Fast Fourier Transform (FFT) computes this in O(N log N) time.

---

## 2. The Quantum QFT

The QFT does the *same transform*, but on the **amplitudes** of a quantum state.
It acts on a basis state |j⟩ as:

```
              1     N-1
QFT|j⟩  =  ─────  Σ   e^(2πi·jk/N) |k⟩
            √N    k=0
```

For an arbitrary state `Σ x_j |j⟩`, the QFT outputs `Σ y_k |k⟩` where the `y_k`
are exactly the classical DFT coefficients of the `x_j`.

With `N = 2ⁿ` (n qubits), this requires only **O(n²) gates** — compared to
O(n·2ⁿ) for the classical FFT on the same-size data.

> ⚠️ This is *not* a free speedup. The result is encoded in amplitudes you cannot
> directly read; you only get one bitstring per measurement. The speedup is only
> useful inside larger algorithms (Shor, QPE) that extract a *single* answer.

---

## 3. Building It From Gates

The QFT factorises into a beautiful product form. For each qubit:

1. Apply a **Hadamard** → creates the |0⟩ + e^(iφ)|1⟩ structure.
2. Apply **controlled phase rotations** `R_k` from every less-significant qubit:

```
R_k  =  [ 1      0       ]
        [ 0   e^(2πi/2ᵏ) ]
```

3. After all qubits are processed, **reverse the qubit order** with SWAP gates
   (the QFT naturally outputs bits in reversed order).

### Circuit pattern for 4 qubits

```
q0: ──H──R2──R3──R4───────────────────────×──
q1: ─────●───────────H──R2──R3────────────┼×─
q2: ─────────●───────────●───────H──R2──┼─┼┼─
q3: ─────────────●───────────●───────●──H─×┼─
                                          ×──
```

(`●` = control for the phase rotation on the H-target above it; `×` = final swaps.)

---

## 4. The Inverse QFT

Algorithms like **Shor's** and **Phase Estimation** actually use the *inverse* QFT.
It's the same circuit run backwards with negated phase angles:

```
R_k⁻¹  =  e^(-2πi/2ᵏ) on the |1⟩ component
```

In code: do the SWAPs first, then apply H and CP(−angle) gates in reverse order.
Our `qft_qiskit.py` includes both `qft()` and `inverse_qft()` and verifies that
`QFT → QFT⁻¹` returns the original state (the round-trip test).

---

## 5. Why Probabilities Go Flat

Plug a basis state |j⟩ into the QFT formula. Every output amplitude has magnitude
`1/√N`, so every output **probability is exactly 1/N** — a flat histogram.

The thing that distinguishes one input |j⟩ from another is entirely in the
**relative phases** `e^(2πi·jk/N)`. This is the central idea exploited by:

- **Quantum Phase Estimation** — reads a phase off an eigenvalue
- **Shor's Algorithm** — finds the *period* of a function hidden in those phases

---

## 6. Complexity Comparison

| Transform | Operations | Notes |
|-----------|-----------|-------|
| Naïve DFT | O(N²) | textbook double sum |
| Classical FFT | O(N log N) | Cooley–Tukey |
| **Quantum QFT** | **O((log N)²)** gates | but output is not directly readable |

Here `N = 2ⁿ`, so `log N = n`. The QFT uses `n` Hadamards + `n(n-1)/2` controlled
phase gates + `n/2` swaps ≈ **O(n²)**.
